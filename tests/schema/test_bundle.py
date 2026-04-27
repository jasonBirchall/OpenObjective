"""Tests for schema.bundle — Bundle, Meta, scope-uniqueness."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from schema.bundle import SCHEMA_VERSION, Bundle, Meta, all_slugs
from schema.dashboards import Dashboard, NoteWidget
from schema.services import SLI, SLO, Service
from schema.teams import APIToken, Membership, Team
from schema.users import User


def _meta() -> Meta:
    return Meta(schema_version="1")


class DescribeMeta:
    def it_pins_schema_version_to_one(self) -> None:
        assert SCHEMA_VERSION == "1"
        assert Meta(schema_version="1").schema_version == "1"

    def it_rejects_a_different_schema_version(self) -> None:
        with pytest.raises(ValidationError):
            Meta(schema_version="2")  # type: ignore[arg-type]


class DescribeEmptyBundle:
    def it_constructs_with_just_meta(self) -> None:
        bundle = Bundle(meta=_meta())
        assert bundle.users == []
        assert bundle.teams == []


class DescribeUserScopeUniqueness:
    def it_rejects_two_users_with_the_same_slug(self) -> None:
        with pytest.raises(ValidationError) as exc:
            Bundle(
                meta=_meta(),
                users=[
                    User(slug="alice", name="A1", email="a@example.org"),
                    User(slug="alice", name="A2", email="a2@example.org"),
                ],
            )
        assert "user.slug" in str(exc.value)


class DescribeTeamScopeUniqueness:
    def it_rejects_duplicate_team_slugs(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                teams=[Team(slug="checkout", name="C1"), Team(slug="checkout", name="C2")],
            )


class DescribeMembershipUniquenessWithinATeam:
    def it_rejects_a_user_appearing_twice_in_the_same_team(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                teams=[
                    Team(
                        slug="checkout",
                        name="Checkout",
                        members=[Membership(user="alice"), Membership(user="alice")],
                    )
                ],
            )

    def it_allows_the_same_user_in_two_different_teams(self) -> None:
        bundle = Bundle(
            meta=_meta(),
            teams=[
                Team(slug="checkout", name="C", members=[Membership(user="alice")]),
                Team(slug="payments", name="P", members=[Membership(user="alice")]),
            ],
        )
        assert len(bundle.teams) == 2


class DescribeAPITokenUniquenessWithinATeam:
    def it_rejects_duplicate_token_slugs_within_a_team(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                teams=[
                    Team(
                        slug="checkout",
                        name="Checkout",
                        api_tokens=[APIToken(slug="ci"), APIToken(slug="ci")],
                    )
                ],
            )

    def it_allows_same_token_slug_in_different_teams(self) -> None:
        bundle = Bundle(
            meta=_meta(),
            teams=[
                Team(slug="checkout", name="C", api_tokens=[APIToken(slug="ci")]),
                Team(slug="payments", name="P", api_tokens=[APIToken(slug="ci")]),
            ],
        )
        assert bundle.teams[0].api_tokens[0].slug == "ci"


class DescribeServiceScopeUniqueness:
    def it_rejects_duplicate_services_within_one_team(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                services=[
                    Service(slug="api", team="checkout", name="A"),
                    Service(slug="api", team="checkout", name="B"),
                ],
            )

    def it_allows_the_same_service_slug_under_different_teams(self) -> None:
        bundle = Bundle(
            meta=_meta(),
            services=[
                Service(slug="api", team="checkout", name="C-API"),
                Service(slug="api", team="payments", name="P-API"),
            ],
        )
        assert len(bundle.services) == 2


class DescribeSLIScopeUniqueness:
    def it_rejects_duplicate_sli_slugs_under_one_service(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                slis=[
                    SLI(
                        slug="avail",
                        service="checkout.api",
                        name="A",
                        expected_cadence="60s",
                        staleness_threshold="5m",
                    ),
                    SLI(
                        slug="avail",
                        service="checkout.api",
                        name="B",
                        expected_cadence="60s",
                        staleness_threshold="5m",
                    ),
                ],
            )


class DescribeSLOScopeUniqueness:
    def it_rejects_duplicate_slo_slugs_under_one_sli(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                slos=[
                    SLO(
                        slug="x",
                        sli="checkout.api.avail",
                        name="X",
                        target_percent=99.9,
                        window="28d",
                    ),
                    SLO(
                        slug="x",
                        sli="checkout.api.avail",
                        name="X2",
                        target_percent=99.99,
                        window="28d",
                    ),
                ],
            )


class DescribeDashboardScopeUniqueness:
    def it_rejects_duplicate_dashboard_slugs_within_a_team(self) -> None:
        with pytest.raises(ValidationError):
            Bundle(
                meta=_meta(),
                dashboards=[
                    Dashboard(slug="d", team="checkout", name="D1"),
                    Dashboard(slug="d", team="checkout", name="D2"),
                ],
            )

    def it_allows_the_same_dashboard_slug_under_different_teams(self) -> None:
        bundle = Bundle(
            meta=_meta(),
            dashboards=[
                Dashboard(slug="overview", team="checkout", name="C overview"),
                Dashboard(slug="overview", team="payments", name="P overview"),
            ],
        )
        assert len(bundle.dashboards) == 2


class DescribeStrictSchema:
    def it_rejects_unknown_top_level_keys(self) -> None:
        with pytest.raises(ValidationError):
            Bundle.model_validate({"meta": {"schema_version": "1"}, "junk": []})


class DescribeAllSlugs:
    def it_yields_every_declared_slug(self) -> None:
        bundle = Bundle(
            meta=_meta(),
            users=[User(slug="alice", name="Alice", email="a@example.org")],
            teams=[
                Team(slug="checkout", name="C", api_tokens=[APIToken(slug="ci")]),
            ],
            services=[Service(slug="api", team="checkout", name="API")],
            slis=[
                SLI(
                    slug="avail",
                    service="checkout.api",
                    name="A",
                    expected_cadence="60s",
                    staleness_threshold="5m",
                )
            ],
            slos=[
                SLO(
                    slug="avail-28d",
                    sli="checkout.api.avail",
                    name="A28",
                    target_percent=99.9,
                    window="28d",
                )
            ],
            dashboards=[
                Dashboard(
                    slug="ov",
                    team="checkout",
                    name="Overview",
                    widgets=[
                        NoteWidget(
                            type="note",
                            body="hi",
                            column=1,
                            row=1,
                            width=4,
                            height=1,
                        )
                    ],
                )
            ],
        )
        slugs = set(all_slugs(bundle))
        assert slugs == {
            "alice",
            "checkout",
            "ci",
            "api",
            "avail",
            "avail-28d",
            "ov",
        }
