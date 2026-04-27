"""Service, SLI, and SLO entities (SPEC §6).

These are top-level arrays in TOML (``[[service]]``, ``[[sli]]``,
``[[slo]]``). Cross-references are validated for *shape* only; whether
the referenced entity exists in the bundle is the validator's concern
(PR-16).
"""

from __future__ import annotations

import math

from pydantic import Field, model_validator

from apps.core.duration import parse_duration
from schema._base import SchemaModel
from schema._types import Duration, ServiceRef, SLIRef, Slug, TeamRef

_TARGET_PERCENT_DECIMAL_PLACES = 3


class Service(SchemaModel):
    slug: Slug
    team: TeamRef
    name: str
    description: str = ""


class SLI(SchemaModel):
    """Service Level Indicator.

    ``staleness_threshold`` must be at least ``expected_cadence`` so
    that staleness flags only fire after the cadence has demonstrably
    been missed (SPEC §6.1).
    """

    slug: Slug
    service: ServiceRef
    name: str
    description: str = ""
    expected_cadence: Duration
    staleness_threshold: Duration

    @model_validator(mode="after")
    def _staleness_threshold_at_least_cadence(self) -> SLI:
        cadence = parse_duration(self.expected_cadence)
        threshold = parse_duration(self.staleness_threshold)
        if threshold < cadence:
            raise ValueError(
                f"staleness_threshold ({self.staleness_threshold}) must be greater "
                f"than or equal to expected_cadence ({self.expected_cadence})."
            )
        return self


class SLO(SchemaModel):
    """Service Level Objective.

    ``target_percent`` must lie strictly between 0 and 100 with at
    most three decimal places (SPEC §6.1). The ``window`` is a rolling
    duration; calendar windows are explicitly out of scope for v1.
    """

    slug: Slug
    sli: SLIRef
    name: str
    description: str = ""
    target_percent: float = Field(gt=0.0, lt=100.0)
    window: Duration

    @model_validator(mode="after")
    def _target_percent_decimal_places(self) -> SLO:
        scaled = self.target_percent * (10**_TARGET_PERCENT_DECIMAL_PLACES)
        if not math.isclose(scaled, round(scaled), abs_tol=1e-6):
            raise ValueError(
                f"target_percent supports up to {_TARGET_PERCENT_DECIMAL_PLACES} "
                f"decimal places; got {self.target_percent}."
            )
        return self
