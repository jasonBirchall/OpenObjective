"""Annotated string types shared across schema entities.

These types wrap the kernel validators (``apps.core.slug``,
``apps.core.duration``) in Pydantic ``AfterValidator`` annotations so
that field-level validation runs through a single, well-tested code
path rather than being duplicated per entity.

Reference shapes (``ServiceRef``, ``SLIRef``, ``SLORef``,
``UserRef``, ``TeamRef``) validate the *shape* of a dotted-slug
reference — that every component is a valid slug and that the depth
matches the SPEC's expectation. They deliberately do not check that
the referenced entity exists: cross-bundle resolution lands with the
validator in PR-16.
"""

from __future__ import annotations

import re
from typing import Annotated, Final

from pydantic import AfterValidator

from apps.core.duration import parse_duration
from apps.core.exceptions import InvalidDurationError, InvalidSlugError
from apps.core.slug import validate_slug

_EMAIL_PATTERN: Final[re.Pattern[str]] = re.compile(r"\A[^@\s]+@[^@\s]+\.[^@\s]+\Z")


def _check_slug(value: str) -> str:
    try:
        validate_slug(value)
    except InvalidSlugError as exc:
        raise ValueError(str(exc)) from exc
    return value


def _check_duration(value: str) -> str:
    try:
        parse_duration(value)
    except InvalidDurationError as exc:
        raise ValueError(str(exc)) from exc
    return value


def _check_email(value: str) -> str:
    if not isinstance(value, str) or not _EMAIL_PATTERN.match(value):
        raise ValueError("Email address is not in a recognised form.")
    return value


def _make_ref_check(depth: int, label: str) -> AfterValidator:
    def check(value: str) -> str:
        if not isinstance(value, str):
            raise ValueError(f"{label} must be a string.")
        parts = value.split(".")
        if len(parts) != depth:
            raise ValueError(
                f"{label} must be {depth} dotted slug component(s); got {len(parts)} in {value!r}."
            )
        for part in parts:
            try:
                validate_slug(part)
            except InvalidSlugError as exc:
                raise ValueError(f"{label} component {part!r} is not a valid slug: {exc}") from exc
        return value

    return AfterValidator(check)


Slug = Annotated[str, AfterValidator(_check_slug)]
"""Single kernel slug per ``apps.core.slug``."""

Duration = Annotated[str, AfterValidator(_check_duration)]
"""ISO-8601 or compact-SRE duration per ``apps.core.duration``."""

Email = Annotated[str, AfterValidator(_check_email)]
"""Loose email check; the validator (PR-16) may apply stricter rules."""

UserRef = Annotated[str, _make_ref_check(1, "User reference")]
"""``user`` — single slug."""

TeamRef = Annotated[str, _make_ref_check(1, "Team reference")]
"""``team`` — single slug."""

ServiceRef = Annotated[str, _make_ref_check(2, "Service reference")]
"""``team.service`` — two-part dotted slug."""

SLIRef = Annotated[str, _make_ref_check(3, "SLI reference")]
"""``team.service.sli`` — three-part dotted slug."""

SLORef = Annotated[str, _make_ref_check(3, "SLO reference")]
"""``team.service.slo`` — three-part dotted slug.

Matches the illustrative form in SPEC §6: a widget slo-card writes
``slo = "checkout.api.availability-28d"``. The intermediate SLI level
is elided because SLO slugs are expected to be unambiguous within a
service. SPEC §13.3 flags reference style as an open question; if the
canonical form lands on the four-part ``team.service.sli.slo`` shape
later, this changes here in one place.
"""
