"""Tests for schema.teams — Team, Membership, APIToken."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from schema.teams import APIToken, Membership, Team


class DescribeMembership:
    def it_defaults_role_to_member(self) -> None:
        m = Membership(user="alice")
        assert m.role == "member"

    def it_rejects_a_non_member_role(self) -> None:
        with pytest.raises(ValidationError):
            Membership(user="alice", role="admin")  # type: ignore[arg-type]

    def it_rejects_an_invalid_user_ref_shape(self) -> None:
        with pytest.raises(ValidationError):
            Membership(user="alice.bob")

    def it_rejects_an_invalid_user_slug(self) -> None:
        with pytest.raises(ValidationError):
            Membership(user="Alice")


class DescribeAPIToken:
    def it_constructs_with_a_slug_and_optional_description(self) -> None:
        t = APIToken(slug="ci-pusher", description="CI")
        assert t.slug == "ci-pusher"
        assert t.description == "CI"

    def it_defaults_description_to_empty(self) -> None:
        t = APIToken(slug="ci-pusher")
        assert t.description == ""

    def it_has_no_secret_field(self) -> None:
        # Per SECURITY_REVIEW M-10/M-11/M-12 secrets must never appear
        # in TOML; ``extra='forbid'`` ensures unknown fields like
        # ``secret`` are rejected outright.
        with pytest.raises(ValidationError):
            APIToken(slug="ci-pusher", secret="leaky")  # type: ignore[call-arg]


class DescribeTeam:
    def it_constructs_with_minimal_fields(self) -> None:
        team = Team(slug="checkout", name="Checkout")
        assert team.members == []
        assert team.api_tokens == []

    def it_accepts_nested_members_and_api_tokens(self) -> None:
        team = Team(
            slug="checkout",
            name="Checkout",
            members=[Membership(user="alice")],
            api_tokens=[APIToken(slug="ci")],
        )
        assert team.members[0].user == "alice"
        assert team.api_tokens[0].slug == "ci"

    def it_accepts_toml_singular_aliases(self) -> None:
        team = Team.model_validate(
            {
                "slug": "checkout",
                "name": "Checkout",
                "member": [{"user": "alice"}],
                "api_token": [{"slug": "ci"}],
            }
        )
        assert team.members[0].user == "alice"
        assert team.api_tokens[0].slug == "ci"

    def it_rejects_an_invalid_slug(self) -> None:
        with pytest.raises(ValidationError):
            Team(slug="Checkout", name="Checkout")
