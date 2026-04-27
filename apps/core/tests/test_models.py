"""Tests for apps.core.models — abstract mixins.

The mixins are abstract; we verify them via Django's ``_meta`` API
rather than persisting rows. Concrete subclasses (with their own
migrations) land in PR-03 onward.
"""

from __future__ import annotations

from apps.core.models import NAME_MAX_LENGTH, NamedSlugModel, TimestampedModel
from apps.core.slug import SLUG_MAX_LENGTH


class DescribeTimestampedModel:
    def it_is_abstract(self) -> None:
        assert TimestampedModel._meta.abstract is True

    def it_declares_created_at_and_updated_at(self) -> None:
        names = {f.name for f in TimestampedModel._meta.get_fields()}
        assert {"created_at", "updated_at"} <= names

    def it_indexes_created_at(self) -> None:
        created_at = TimestampedModel._meta.get_field("created_at")
        assert created_at.db_index is True

    def it_uses_auto_now_add_for_created_at(self) -> None:
        created_at = TimestampedModel._meta.get_field("created_at")
        assert created_at.auto_now_add is True

    def it_uses_auto_now_for_updated_at(self) -> None:
        updated_at = TimestampedModel._meta.get_field("updated_at")
        assert updated_at.auto_now is True


class DescribeNamedSlugModel:
    def it_is_abstract(self) -> None:
        assert NamedSlugModel._meta.abstract is True

    def it_declares_a_slug_with_kernel_max_length(self) -> None:
        slug = NamedSlugModel._meta.get_field("slug")
        assert slug.max_length == SLUG_MAX_LENGTH

    def it_declares_a_name_with_documented_max_length(self) -> None:
        name = NamedSlugModel._meta.get_field("name")
        assert name.max_length == NAME_MAX_LENGTH
