"""The top-level Bundle and ``meta`` block (SPEC §6).

A Bundle is the in-memory representation of a TOML configuration after
parsing. It enforces:

* ``meta.schema_version == "1"`` for v1 (bumps land with breaking
  changes per SPEC §10).
* Slugs are unique within their parent scope (SPEC §5).

It does **not** check that cross-references resolve to declared
entities — that is the validator's job (PR-16). The Bundle is the
shape contract; cross-bundle existence is a separate concern that
needs the parsed bundle in hand.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import Literal

from pydantic import Field, model_validator

from schema._base import SchemaModel
from schema.dashboards import Dashboard
from schema.services import SLI, SLO, Service
from schema.teams import Team
from schema.users import User

SCHEMA_VERSION: Literal["1"] = "1"


class Meta(SchemaModel):
    schema_version: Literal["1"]


def _require_unique[T](
    items: Sequence[T],
    key_fn: Callable[[T], object],
    scope_label: str,
) -> None:
    seen: set[object] = set()
    duplicates: list[object] = []
    for item in items:
        key = key_fn(item)
        if key in seen and key not in duplicates:
            duplicates.append(key)
        seen.add(key)
    if duplicates:
        raise ValueError(f"Duplicate {scope_label}: {duplicates}")


class Bundle(SchemaModel):
    """A complete TOML configuration bundle."""

    meta: Meta
    users: list[User] = Field(default_factory=list, alias="user")
    teams: list[Team] = Field(default_factory=list, alias="team")
    services: list[Service] = Field(default_factory=list, alias="service")
    slis: list[SLI] = Field(default_factory=list, alias="sli")
    slos: list[SLO] = Field(default_factory=list, alias="slo")
    dashboards: list[Dashboard] = Field(default_factory=list, alias="dashboard")

    @model_validator(mode="after")
    def _scope_unique_slugs(self) -> Bundle:
        # Globally unique entities (no parent within the bundle).
        _require_unique(self.users, lambda u: u.slug, "user.slug")
        _require_unique(self.teams, lambda t: t.slug, "team.slug")

        # Per-team uniqueness for nested members and api_tokens.
        for team in self.teams:
            _require_unique(
                team.members,
                lambda m: m.user,
                f"team[{team.slug}].member.user",
            )
            _require_unique(
                team.api_tokens,
                lambda t: t.slug,
                f"team[{team.slug}].api_token.slug",
            )

        # Entities scoped by a dotted parent reference: services scope
        # by team, SLIs by service, SLOs by SLI, dashboards by team.
        _require_unique(
            self.services,
            lambda s: (s.team, s.slug),
            "(team, service.slug)",
        )
        _require_unique(
            self.slis,
            lambda s: (s.service, s.slug),
            "(service, sli.slug)",
        )
        _require_unique(
            self.slos,
            lambda s: (s.sli, s.slug),
            "(sli, slo.slug)",
        )
        _require_unique(
            self.dashboards,
            lambda d: (d.team, d.slug),
            "(team, dashboard.slug)",
        )
        return self


def all_slugs(bundle: Bundle) -> Iterable[str]:
    """Yield every declared slug in the bundle. Useful for diagnostics."""
    yield from (u.slug for u in bundle.users)
    for team in bundle.teams:
        yield team.slug
        yield from (t.slug for t in team.api_tokens)
    yield from (s.slug for s in bundle.services)
    yield from (s.slug for s in bundle.slis)
    yield from (s.slug for s in bundle.slos)
    yield from (d.slug for d in bundle.dashboards)
