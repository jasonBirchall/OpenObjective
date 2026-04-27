"""Tests for schema._types — annotated string types and reference shapes."""

from __future__ import annotations

import pytest
from pydantic import BaseModel, ValidationError

from schema._types import (
    Duration,
    Email,
    ServiceRef,
    SLIRef,
    SLORef,
    Slug,
    TeamRef,
    UserRef,
)


class _SlugHolder(BaseModel):
    value: Slug


class _DurationHolder(BaseModel):
    value: Duration


class _EmailHolder(BaseModel):
    value: Email


class _ServiceRefHolder(BaseModel):
    value: ServiceRef


class _SLIRefHolder(BaseModel):
    value: SLIRef


class _SLORefHolder(BaseModel):
    value: SLORef


class _UserRefHolder(BaseModel):
    value: UserRef


class _TeamRefHolder(BaseModel):
    value: TeamRef


class DescribeSlug:
    def it_accepts_a_valid_slug(self) -> None:
        assert _SlugHolder(value="checkout-api").value == "checkout-api"

    @pytest.mark.parametrize(
        "bad",
        [
            "Checkout",
            "checkout_api",
            "-checkout",
            "checkout-",
            "check--out",
            "",
        ],
    )
    def it_rejects_invalid_slugs(self, bad: str) -> None:
        with pytest.raises(ValidationError):
            _SlugHolder(value=bad)


class DescribeDuration:
    @pytest.mark.parametrize("good", ["60s", "5m", "PT5M", "P7D", "P3W", "P1DT12H"])
    def it_accepts_valid_durations(self, good: str) -> None:
        assert _DurationHolder(value=good).value == good

    @pytest.mark.parametrize("bad", ["", "5y", "P", "PT", "60", " 60s ", "P 7D"])
    def it_rejects_invalid_durations(self, bad: str) -> None:
        with pytest.raises(ValidationError):
            _DurationHolder(value=bad)


class DescribeEmail:
    @pytest.mark.parametrize(
        "good",
        [
            "alice@example.org",
            "first.last+tag@sub.example.co.uk",
        ],
    )
    def it_accepts_well_formed_emails(self, good: str) -> None:
        assert _EmailHolder(value=good).value == good

    @pytest.mark.parametrize(
        "bad",
        [
            "",
            "no-at-sign",
            "no-domain@",
            "@no-local",
            "spaces in@example.org",
            "two@at@signs.org",
            "missing-tld@example",
        ],
    )
    def it_rejects_malformed_emails(self, bad: str) -> None:
        with pytest.raises(ValidationError):
            _EmailHolder(value=bad)


class DescribeReferenceShapes:
    def it_accepts_a_one_part_user_ref(self) -> None:
        assert _UserRefHolder(value="alice").value == "alice"

    def it_accepts_a_one_part_team_ref(self) -> None:
        assert _TeamRefHolder(value="checkout").value == "checkout"

    def it_accepts_a_two_part_service_ref(self) -> None:
        assert _ServiceRefHolder(value="checkout.api").value == "checkout.api"

    def it_accepts_a_three_part_sli_ref(self) -> None:
        assert _SLIRefHolder(value="checkout.api.availability").value == (
            "checkout.api.availability"
        )

    def it_accepts_a_three_part_slo_ref(self) -> None:
        # Per SPEC §6: ``team.service.slo`` (the SLI level is elided).
        assert _SLORefHolder(value="checkout.api.availability-28d").value == (
            "checkout.api.availability-28d"
        )

    def it_rejects_a_four_part_slo_ref(self) -> None:
        with pytest.raises(ValidationError):
            _SLORefHolder(value="checkout.api.avail.availability-28d")

    @pytest.mark.parametrize(
        "value",
        [
            "checkout",
            "checkout.api.availability",
            "checkout..api",
            "Checkout.api",
            "",
        ],
    )
    def it_rejects_a_service_ref_of_the_wrong_depth_or_shape(self, value: str) -> None:
        with pytest.raises(ValidationError):
            _ServiceRefHolder(value=value)

    @pytest.mark.parametrize(
        "value",
        [
            "checkout",
            "checkout.api",
            "checkout.api.avail.extra",
            "Checkout.api.avail",
            "checkout.api.AVAIL",
        ],
    )
    def it_rejects_an_sli_ref_of_the_wrong_depth_or_shape(self, value: str) -> None:
        with pytest.raises(ValidationError):
            _SLIRefHolder(value=value)

    def it_rejects_a_user_ref_with_dots(self) -> None:
        with pytest.raises(ValidationError):
            _UserRefHolder(value="alice.bob")

    def it_rejects_non_string_input(self) -> None:
        with pytest.raises(ValidationError):
            _SLIRefHolder(value=42)  # type: ignore[arg-type]
