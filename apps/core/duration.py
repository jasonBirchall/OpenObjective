"""Duration parser — ISO-8601 and compact SRE notation.

Per SPEC §6.1 durations are written in TOML as either:

* ISO-8601 — ``PT5M``, ``P7D``, ``P1DT12H``, ``P3W`` …
* compact SRE — ``60s``, ``5m``, ``7d`` …

This parser returns a :class:`~datetime.timedelta`. Months and years
are deliberately not supported — their length is calendar-dependent and
the SLO/staleness windows in the spec require fixed-length durations.
"""

from __future__ import annotations

import re
from datetime import timedelta
from typing import Final

from apps.core.exceptions import InvalidDurationError

# Compact SRE: integer + single unit char.
_COMPACT_PATTERN: Final[re.Pattern[str]] = re.compile(r"\A(\d+)(s|m|h|d|w)\Z")

# ISO-8601 weeks-only form. ISO permits the weeks designator only when
# it is the sole component, so it gets its own regex.
_ISO_WEEKS_PATTERN: Final[re.Pattern[str]] = re.compile(r"\AP(\d+)W\Z")

# ISO-8601 general form: P[nD][T[nH][nM][nS]] with at least one component.
# The ``(?!$)`` anchors against bare ``P``; ``(?=\d)`` anchors against bare
# ``T`` followed by no H/M/S parts.
_ISO_GENERAL_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"\AP(?!$)"
    r"(?:(\d+)D)?"
    r"(?:T(?=\d)(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?"
    r"\Z"
)

_COMPACT_UNIT_TO_KW: Final[dict[str, str]] = {
    "s": "seconds",
    "m": "minutes",
    "h": "hours",
    "d": "days",
    "w": "weeks",
}

_DURATION_HELP: Final[str] = (
    "Duration must be ISO-8601 (e.g. 'PT5M', 'P7D') or compact SRE "
    "notation (e.g. '60s', '5m', '7d')."
)


def parse_duration(value: str) -> timedelta:
    """Parse ``value`` as a duration. Return a :class:`~datetime.timedelta`.

    Raises :class:`~apps.core.exceptions.InvalidDurationError` if
    ``value`` is not a recognised form. Surrounding whitespace is
    rejected — TOML-quoted values must contain only the duration text.

    Returns a timedelta; positive-duration constraints are enforced at
    the model layer (PR-05).
    """
    if not isinstance(value, str):
        raise InvalidDurationError("Duration must be a string.")
    if not value:
        raise InvalidDurationError("Duration must not be empty.")

    compact = _COMPACT_PATTERN.match(value)
    if compact:
        amount = int(compact.group(1))
        kw = _COMPACT_UNIT_TO_KW[compact.group(2)]
        return timedelta(**{kw: amount})

    weeks = _ISO_WEEKS_PATTERN.match(value)
    if weeks:
        return timedelta(weeks=int(weeks.group(1)))

    iso = _ISO_GENERAL_PATTERN.match(value)
    if iso:
        days, hours, minutes, seconds = iso.group(1, 2, 3, 4)
        return timedelta(
            days=int(days or 0),
            hours=int(hours or 0),
            minutes=int(minutes or 0),
            seconds=int(seconds or 0),
        )

    raise InvalidDurationError(_DURATION_HELP)
