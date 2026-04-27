"""Tests for apps.core.errors — error envelope shape."""

from __future__ import annotations

import dataclasses

import pytest

from apps.core.errors import ErrorEnvelope, render_error


class DescribeErrorEnvelope:
    def it_renders_the_canonical_envelope_shape(self) -> None:
        env = ErrorEnvelope(code="invalid_input", message="Bad request")
        assert env.to_dict() == {
            "error": {
                "code": "invalid_input",
                "message": "Bad request",
                "details": {},
            }
        }

    def it_includes_details_when_provided(self) -> None:
        env = ErrorEnvelope(
            code="invalid_slug",
            message="Slug failed validation.",
            details={"field": "team.slug", "value_length": 65},
        )
        assert env.to_dict()["error"]["details"] == {
            "field": "team.slug",
            "value_length": 65,
        }

    def it_defensively_copies_details_on_render(self) -> None:
        original: dict[str, object] = {"k": "v"}
        env = ErrorEnvelope(code="x", message="y", details=original)
        rendered = env.to_dict()
        rendered["error"]["details"]["k"] = "mutated"  # type: ignore[index]
        assert original == {"k": "v"}

    def it_defensively_copies_details_at_construction(self) -> None:
        original: dict[str, object] = {"k": "v"}
        env = ErrorEnvelope(code="x", message="y", details=original)
        original["k"] = "mutated"
        original["new"] = "leak"
        assert env.to_dict()["error"]["details"] == {"k": "v"}

    def it_is_frozen(self) -> None:
        env = ErrorEnvelope(code="x", message="y")
        with pytest.raises(dataclasses.FrozenInstanceError):
            env.code = "z"  # type: ignore[misc]


class DescribeRenderError:
    def it_returns_the_envelope_dict_directly(self) -> None:
        assert render_error("not_found", "Missing") == {
            "error": {
                "code": "not_found",
                "message": "Missing",
                "details": {},
            }
        }

    def it_accepts_optional_details(self) -> None:
        result = render_error("rate_limited", "Slow down", {"retry_after": 60})
        assert result["error"]["details"] == {"retry_after": 60}
