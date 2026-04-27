"""Enforce the per-app import DAG documented in CLAUDE.md.

Walks every ``.py`` file under ``apps/`` and rejects any cross-app import
that the layering rules do not permit. Also fails if a directory is added
under ``apps/`` without being registered in :data:`ALLOWED_IMPORTS` — a
silent new app would otherwise ride in under ``__getattr__`` magic.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
APPS_DIR = REPO_ROOT / "apps"

# Allowed imports per app. See CLAUDE.md § App boundaries.
#
# teams ← reliability ← events
#                     ↖
#                      dashboards
#        ↑           ↗
#        ↑          ↗
#    reconcile, web  (top layer; may import from all domain apps)
#
# core is the shared kernel; every app may import from it.
ALLOWED_IMPORTS: dict[str, frozenset[str]] = {
    "core": frozenset(),
    "teams": frozenset({"core"}),
    "reliability": frozenset({"core", "teams"}),
    "events": frozenset({"core", "teams", "reliability"}),
    "dashboards": frozenset({"core", "teams", "reliability"}),
    "reconcile": frozenset({"core", "teams", "reliability", "events", "dashboards"}),
    "web": frozenset({"core", "teams", "reliability", "events", "dashboards", "reconcile"}),
}

ALL_APPS: frozenset[str] = frozenset(ALLOWED_IMPORTS)


def _iter_py_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*.py"):
        relative = path.relative_to(root).parts
        # Skip __pycache__, migrations, and tests. Tests legitimately
        # reach across app boundaries to assemble integration scenarios;
        # the import DAG governs production code only.
        if any(part in {"__pycache__", "migrations", "tests"} for part in relative):
            continue
        # Skip files directly under apps/ (e.g. apps/__init__.py); they
        # aren't owned by any single app.
        if len(relative) < 2:
            continue
        yield path


def _source_app(path: Path) -> str:
    return path.relative_to(APPS_DIR).parts[0]


def _file_package(path: Path) -> list[str]:
    """Dotted-path components of a file's containing package."""
    relative = path.relative_to(REPO_ROOT).parts
    return list(relative[:-1])


def _resolve_relative(level: int, module: str | None, from_pkg: list[str]) -> str | None:
    """Resolve a relative import against the current package."""
    if level == 0:
        return module
    strip = level - 1
    if strip > len(from_pkg):
        return None
    base = from_pkg[: len(from_pkg) - strip]
    parts = list(base)
    if module:
        parts.append(module)
    return ".".join(parts) if parts else None


def _target_app(absolute_module: str | None) -> str | None:
    if not absolute_module:
        return None
    parts = absolute_module.split(".")
    if len(parts) < 2 or parts[0] != "apps":
        return None
    candidate = parts[1]
    return candidate if candidate in ALL_APPS else None


def _imports_in(path: Path) -> Iterable[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    from_pkg = _file_package(path)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom):
            resolved = _resolve_relative(node.level, node.module, from_pkg)
            if resolved is not None:
                yield resolved


def test_apps_directory_matches_the_dag() -> None:
    on_disk = {
        entry.name
        for entry in APPS_DIR.iterdir()
        if entry.is_dir() and (entry / "__init__.py").exists()
    }
    missing = ALL_APPS - on_disk
    unregistered = on_disk - ALL_APPS
    assert not missing, f"DAG declares apps with no directory: {sorted(missing)}"
    assert not unregistered, (
        f"apps/ contains directories not in the DAG: {sorted(unregistered)}. "
        "Add them to ALLOWED_IMPORTS in this test."
    )


def test_no_cross_app_import_violates_the_dag() -> None:
    violations: list[str] = []
    for path in _iter_py_files(APPS_DIR):
        src = _source_app(path)
        allowed = ALLOWED_IMPORTS[src]
        for imported in _imports_in(path):
            tgt = _target_app(imported)
            if tgt is None or tgt == src:
                continue
            if tgt not in allowed:
                rel = path.relative_to(REPO_ROOT)
                permitted = sorted(allowed) or ["∅"]
                violations.append(f"{rel}: apps.{src} imports apps.{tgt} (allowed: {permitted})")
    assert not violations, "Import DAG violations:\n  " + "\n  ".join(violations)
