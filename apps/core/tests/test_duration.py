"""Tests for apps.core.duration — ISO-8601 + compact SRE notation."""

from __future__ import annotations

from datetime import timedelta

import pytest

from apps.core.duration import parse_duration
from apps.core.exceptions import InvalidDurationError


class DescribeParseDurationCompact:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("60s", timedelta(seconds=60)),
            ("5m", timedelta(minutes=5)),
            ("2h", timedelta(hours=2)),
            ("7d", timedelta(days=7)),
            ("4w", timedelta(weeks=4)),
            ("0d", timedelta(0)),
            ("0s", timedelta(0)),
            ("9999d", timedelta(days=9999)),
        ],
    )
    def it_parses_each_supported_unit(self, text: str, expected: timedelta) -> None:
        assert parse_duration(text) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "5y",  # year — calendar-dependent, unsupported
            "5M",  # uppercase compact unit
            "5D",
            "5",  # no unit
            "-5m",  # negative
            "5.5m",  # fractional
            "m5",  # unit before number
        ],
    )
    def it_rejects_malformed_compact(self, value: str) -> None:
        with pytest.raises(InvalidDurationError):
            parse_duration(value)


class DescribeParseDurationIso8601:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("PT5M", timedelta(minutes=5)),
            ("PT60S", timedelta(seconds=60)),
            ("PT1H", timedelta(hours=1)),
            ("P7D", timedelta(days=7)),
            ("P28D", timedelta(days=28)),
            ("P3W", timedelta(weeks=3)),
            ("P1DT12H", timedelta(days=1, hours=12)),
            ("PT1H30M", timedelta(hours=1, minutes=30)),
            ("P1DT2H3M4S", timedelta(days=1, hours=2, minutes=3, seconds=4)),
            ("P0D", timedelta(0)),
        ],
    )
    def it_parses_iso_8601_forms(self, text: str, expected: timedelta) -> None:
        assert parse_duration(text) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "P",  # no components
            "PT",  # T with no components
            "P1DT",  # T present but bare
            "p7d",  # lowercase prefix
            "PT5m",  # lowercase unit designator
            "P1.5D",  # fractional days
            "PT1.5H",  # fractional hours
            "P1Y",  # years unsupported
            "P1MO",  # months unsupported
            "PT60",  # number without designator
            "P 7D",  # whitespace inside
            "P-7D",  # negative
        ],
    )
    def it_rejects_malformed_iso_8601(self, value: str) -> None:
        with pytest.raises(InvalidDurationError):
            parse_duration(value)


class DescribeParseDurationInvalidInput:
    def it_rejects_non_string_input(self) -> None:
        with pytest.raises(InvalidDurationError):
            parse_duration(60)  # type: ignore[arg-type]
        with pytest.raises(InvalidDurationError):
            parse_duration(None)  # type: ignore[arg-type]

    def it_rejects_empty_strings(self) -> None:
        with pytest.raises(InvalidDurationError):
            parse_duration("")

    def it_rejects_whitespace_only_strings(self) -> None:
        with pytest.raises(InvalidDurationError):
            parse_duration("   ")

    def it_rejects_surrounding_whitespace(self) -> None:
        # Consistent with the rejection of internal whitespace (e.g. "P 7D"):
        # TOML-quoted values must contain only the duration text.
        with pytest.raises(InvalidDurationError):
            parse_duration("  60s  ")
        with pytest.raises(InvalidDurationError):
            parse_duration("\tP7D\n")
        with pytest.raises(InvalidDurationError):
            parse_duration("60s ")
        with pytest.raises(InvalidDurationError):
            parse_duration(" P7D")

    def it_rejects_garbage(self) -> None:
        with pytest.raises(InvalidDurationError):
            parse_duration("garbage")
        with pytest.raises(InvalidDurationError):
            parse_duration("PT5M extra")
