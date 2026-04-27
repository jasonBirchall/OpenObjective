"""Tests for schema.services — Service, SLI, SLO."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from schema.services import SLI, SLO, Service


class DescribeService:
    def it_constructs_with_minimal_fields(self) -> None:
        svc = Service(slug="api", team="checkout", name="API")
        assert svc.team == "checkout"

    def it_rejects_a_team_ref_with_dots(self) -> None:
        with pytest.raises(ValidationError):
            Service(slug="api", team="org.checkout", name="API")

    def it_rejects_an_invalid_slug(self) -> None:
        with pytest.raises(ValidationError):
            Service(slug="API", team="checkout", name="API")


class DescribeSLI:
    def it_constructs_with_threshold_equal_to_cadence(self) -> None:
        sli = SLI(
            slug="avail",
            service="checkout.api",
            name="Availability",
            expected_cadence="60s",
            staleness_threshold="60s",
        )
        assert sli.expected_cadence == "60s"

    def it_constructs_with_threshold_greater_than_cadence(self) -> None:
        sli = SLI(
            slug="avail",
            service="checkout.api",
            name="Availability",
            expected_cadence="60s",
            staleness_threshold="5m",
        )
        assert sli.staleness_threshold == "5m"

    def it_rejects_threshold_less_than_cadence(self) -> None:
        with pytest.raises(ValidationError):
            SLI(
                slug="avail",
                service="checkout.api",
                name="Availability",
                expected_cadence="5m",
                staleness_threshold="60s",
            )

    def it_rejects_a_service_ref_of_wrong_depth(self) -> None:
        with pytest.raises(ValidationError):
            SLI(
                slug="avail",
                service="checkout",
                name="Availability",
                expected_cadence="60s",
                staleness_threshold="5m",
            )

    def it_rejects_an_invalid_duration(self) -> None:
        with pytest.raises(ValidationError):
            SLI(
                slug="avail",
                service="checkout.api",
                name="Availability",
                expected_cadence="garbage",
                staleness_threshold="5m",
            )


class DescribeSLO:
    def it_constructs_with_a_three_decimal_target(self) -> None:
        slo = SLO(
            slug="avail-28d",
            sli="checkout.api.avail",
            name="Avail 28d",
            target_percent=99.999,
            window="28d",
        )
        assert slo.target_percent == pytest.approx(99.999)

    def it_accepts_an_integer_target(self) -> None:
        slo = SLO(
            slug="avail-28d",
            sli="checkout.api.avail",
            name="Avail 28d",
            target_percent=99,
            window="28d",
        )
        assert slo.target_percent == pytest.approx(99.0)

    @pytest.mark.parametrize("bad_target", [0.0, 100.0, -1.0, 100.5, 200])
    def it_rejects_targets_outside_the_open_interval(self, bad_target: float) -> None:
        with pytest.raises(ValidationError):
            SLO(
                slug="avail-28d",
                sli="checkout.api.avail",
                name="Avail 28d",
                target_percent=bad_target,
                window="28d",
            )

    def it_rejects_targets_with_more_than_three_decimal_places(self) -> None:
        with pytest.raises(ValidationError):
            SLO(
                slug="avail-28d",
                sli="checkout.api.avail",
                name="Avail 28d",
                target_percent=99.99991,
                window="28d",
            )

    def it_rejects_an_sli_ref_of_wrong_depth(self) -> None:
        with pytest.raises(ValidationError):
            SLO(
                slug="avail-28d",
                sli="checkout.api",
                name="Avail 28d",
                target_percent=99.9,
                window="28d",
            )

    def it_rejects_an_invalid_window_duration(self) -> None:
        with pytest.raises(ValidationError):
            SLO(
                slug="avail-28d",
                sli="checkout.api.avail",
                name="Avail 28d",
                target_percent=99.9,
                window="forever",
            )
