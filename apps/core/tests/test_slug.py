"""Tests for apps.core.slug — validator + Django field."""

from __future__ import annotations

import pytest
from django.core.exceptions import ValidationError

from apps.core.exceptions import InvalidSlugError
from apps.core.slug import SLUG_MAX_LENGTH, SlugField, validate_slug


class DescribeValidateSlug:
    def it_accepts_a_simple_lowercase_slug(self) -> None:
        validate_slug("checkout")

    @pytest.mark.parametrize(
        "value",
        [
            "checkout-api",
            "a-b-c-d-e",
            "v2",
            "my-slo-28d",
            "1",
            "1-1",
        ],
    )
    def it_accepts_valid_slugs(self, value: str) -> None:
        validate_slug(value)

    def it_accepts_a_slug_at_the_max_length(self) -> None:
        validate_slug("a" * SLUG_MAX_LENGTH)

    def it_rejects_empty_strings(self) -> None:
        with pytest.raises(InvalidSlugError):
            validate_slug("")

    def it_rejects_non_string_input(self) -> None:
        with pytest.raises(InvalidSlugError):
            validate_slug(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidSlugError):
            validate_slug(7)  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        "value",
        [
            "Checkout",
            "checkout_api",
            "-checkout",
            "checkout-",
            "check--out",
            "check.out",
            "check out",
            "café",
            "checkout!",
            "/checkout",
        ],
    )
    def it_rejects_malformed_slugs(self, value: str) -> None:
        with pytest.raises(InvalidSlugError):
            validate_slug(value)

    def it_rejects_strings_longer_than_the_max(self) -> None:
        with pytest.raises(InvalidSlugError):
            validate_slug("a" * (SLUG_MAX_LENGTH + 1))


class DescribeSlugField:
    def it_uses_the_kernel_max_length_by_default(self) -> None:
        field = SlugField()
        assert field.max_length == SLUG_MAX_LENGTH

    def it_indexes_by_default(self) -> None:
        field = SlugField()
        assert field.db_index is True

    def it_honours_an_explicit_max_length_override(self) -> None:
        field = SlugField(max_length=10)
        assert field.max_length == 10

    def it_honours_an_explicit_db_index_override(self) -> None:
        field = SlugField(db_index=False)
        assert field.db_index is False

    def it_rejects_invalid_values_via_django_validators(self) -> None:
        field = SlugField()
        with pytest.raises(ValidationError):
            field.run_validators("Bad Slug")

    def it_accepts_valid_values_via_django_validators(self) -> None:
        field = SlugField()
        field.run_validators("checkout-api")
