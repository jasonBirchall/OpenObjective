"""OpenObjective TOML schema (Pydantic v2).

This package is the authoritative shape contract for TOML
configuration bundles per SPEC §6. It is **Django-independent**: the
CLI (PR-21) and the server reconciler (PR-15+) share these models.

This commit lands the entity models — User, Team, Membership,
APIToken, Service, SLI, SLO, Dashboard, and the four Widget types —
plus the shared annotated string types (kernel-validated slugs,
durations, dotted references) that they build on. The top-level
Bundle and its scope-uniqueness validator land in a follow-up commit.

Per-field validation already live here:

* Slug rules via ``apps.core.slug``.
* Duration rules via ``apps.core.duration``.
* ``0 < target_percent < 100`` to three decimal places (SLO).
* ``staleness_threshold >= expected_cadence`` (SLI).
* Widget grid placement on the 12-column grid.
* Dotted-reference *shape*: every component is a kernel-valid slug at
  the documented depth. Whether the referenced entity is declared
  anywhere in the bundle is left to the validator (PR-16) — that
  needs the parsed bundle in hand.

What this package deliberately does **not** do:

* **TOML loading.** The schema is the contract; the loader (file →
  parsed dict → model validate) lands with PR-16.
* **Cross-widget overlap detection.** Per-widget placement is checked
  here; overlap detection within a dashboard is left to PR-16, since
  the validator must consolidate widgets across multiple TOML files
  declaring the same dashboard before overlap can be sensibly checked
  (SECURITY_REVIEW M-29).
* **Authorisation.** The schema accepts ``is_platform_admin = true``
  on a ``User``; the *applier* refuses such a mutation when submitted
  under a team-scoped key (SECURITY_REVIEW M-51).

The package may import from ``apps.core.slug`` and
``apps.core.duration`` for validation helpers. It does not import any
Django ORM, model, or settings.
"""

from __future__ import annotations

from schema.dashboards import (
    ChartWidget,
    Dashboard,
    Link,
    LinksWidget,
    NoteWidget,
    SLOCardWidget,
    Widget,
)
from schema.services import SLI, SLO, Service
from schema.teams import APIToken, Membership, Team
from schema.users import User

__all__ = [
    "SLI",
    "SLO",
    "APIToken",
    "ChartWidget",
    "Dashboard",
    "Link",
    "LinksWidget",
    "Membership",
    "NoteWidget",
    "SLOCardWidget",
    "Service",
    "Team",
    "User",
    "Widget",
]
