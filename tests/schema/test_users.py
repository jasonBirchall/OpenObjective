"""Tests for schema.users — User entity."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from schema.users import User


class DescribeUser:
    def it_constructs_with_minimal_fields(self) -> None:
        user = User(slug="alice", name="Alice Example", email="alice@example.org")
        assert user.slug == "alice"
        assert user.is_platform_admin is False

    def it_accepts_is_platform_admin_true(self) -> None:
        # The schema accepts this; the applier refuses it under a
        # team-scoped key (SECURITY_REVIEW M-51).
        user = User(
            slug="root",
            name="Root",
            email="root@example.org",
            is_platform_admin=True,
        )
        assert user.is_platform_admin is True

    def it_rejects_an_invalid_slug(self) -> None:
        with pytest.raises(ValidationError):
            User(slug="Alice", name="Alice", email="alice@example.org")

    def it_rejects_a_malformed_email(self) -> None:
        with pytest.raises(ValidationError):
            User(slug="alice", name="Alice", email="not-an-email")

    def it_rejects_unknown_fields(self) -> None:
        with pytest.raises(ValidationError):
            User(  # type: ignore[call-arg]
                slug="alice",
                name="Alice",
                email="alice@example.org",
                unexpected="boom",
            )

    def it_is_frozen(self) -> None:
        user = User(slug="alice", name="Alice", email="alice@example.org")
        with pytest.raises(ValidationError):
            user.slug = "bob"  # type: ignore[misc]
