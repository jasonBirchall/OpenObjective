"""OpenObjective TOML schema (Pydantic v2).

This package is the authoritative shape contract for TOML
configuration bundles per SPEC §6. It is **Django-independent**: the
CLI (PR-21) and the server reconciler (PR-15+) share these models.

What this package does:

* Defines a Pydantic model for every entity type in SPEC §6 — User,
  Team, Membership, APIToken, Service, SLI, SLO, Dashboard, the four
  Widget types, and the top-level Bundle.
* Validates per-field shape: kernel slug rules, kernel duration rules,
  ``0 < target_percent < 100`` to three decimal places,
  ``staleness_threshold >= expected_cadence``, widget grid placement,
  and dotted-reference shape.
* Enforces *scope* slug uniqueness on the Bundle (SPEC §5: every slug
  is unique within its parent scope).

What this package deliberately does **not** do:

* **TOML loading.** The schema is the contract; the loader (file →
  parsed dict → ``Bundle.model_validate``) lands with PR-16.
* **Cross-bundle reference resolution.** Field validators check that
  ``slo.sli`` is shaped as ``team.service.sli`` — three valid slugs
  separated by dots. They do *not* check that the referenced SLI is
  declared anywhere in the bundle. That existence check needs the
  parsed bundle in hand and is the validator's responsibility (PR-16,
  per the apply lifecycle in SPEC §2.3).
* **Widget overlap detection.** Per-widget placement is checked here;
  cross-widget overlap within a dashboard is left to PR-16, since the
  validator must consolidate widgets across multiple TOML files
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

from schema.bundle import SCHEMA_VERSION, Bundle, Meta, all_slugs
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
    "SCHEMA_VERSION",
    "SLI",
    "SLO",
    "APIToken",
    "Bundle",
    "ChartWidget",
    "Dashboard",
    "Link",
    "LinksWidget",
    "Membership",
    "Meta",
    "NoteWidget",
    "SLOCardWidget",
    "Service",
    "Team",
    "User",
    "Widget",
    "all_slugs",
]
