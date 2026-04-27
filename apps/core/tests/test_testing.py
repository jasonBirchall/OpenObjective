"""Tests for apps.core.testing — shared test utilities."""

from __future__ import annotations

from apps.core.slug import validate_slug
from apps.core.testing import unique_name, unique_slug


class DescribeUniqueSlug:
    def it_returns_distinct_values_within_a_run(self) -> None:
        values = {unique_slug() for _ in range(50)}
        assert len(values) == 50

    def it_returns_a_valid_kernel_slug(self) -> None:
        validate_slug(unique_slug())
        validate_slug(unique_slug("svc"))


class DescribeUniqueName:
    def it_returns_distinct_values_within_a_run(self) -> None:
        values = {unique_name() for _ in range(50)}
        assert len(values) == 50

    def it_uses_the_supplied_prefix(self) -> None:
        assert unique_name("Team").startswith("Team ")
