"""Tests for schema.dashboards — widgets and Dashboard."""

from __future__ import annotations

import pytest
from pydantic import TypeAdapter, ValidationError

from schema.dashboards import (
    GRID_COLUMNS,
    ChartWidget,
    Dashboard,
    Link,
    LinksWidget,
    NoteWidget,
    SLOCardWidget,
    Widget,
)

_widget_adapter = TypeAdapter(Widget)


class DescribeSLOCardWidget:
    def it_constructs_with_a_valid_three_part_slo_ref(self) -> None:
        w = SLOCardWidget(
            type="slo_card",
            slo="checkout.api.avail-28d",
            column=1,
            row=1,
            width=6,
            height=2,
        )
        assert w.slo == "checkout.api.avail-28d"

    def it_rejects_an_slo_ref_of_wrong_depth(self) -> None:
        with pytest.raises(ValidationError):
            SLOCardWidget(
                type="slo_card",
                slo="checkout.api",
                column=1,
                row=1,
                width=6,
                height=2,
            )


class DescribeChartWidget:
    def it_constructs_with_an_sli_ref_and_range(self) -> None:
        w = ChartWidget(
            type="chart",
            sli="checkout.api.avail",
            range="7d",
            column=7,
            row=1,
            width=6,
            height=2,
        )
        assert w.range == "7d"


class DescribeNoteWidget:
    def it_accepts_arbitrary_body_text(self) -> None:
        w = NoteWidget(
            type="note",
            body="Primary owner: @alice.",
            column=1,
            row=3,
            width=8,
            height=1,
        )
        assert w.body.startswith("Primary owner")


class DescribeLinksWidget:
    def it_accepts_a_list_of_links(self) -> None:
        w = LinksWidget(
            type="links",
            links=[
                Link(label="Runbook", url="https://runbooks.example.org/checkout"),
                Link(label="Channel", url="slack://channel?team=T&id=C"),
            ],
            column=9,
            row=3,
            width=4,
            height=1,
        )
        assert len(w.links) == 2

    def it_accepts_the_toml_singular_link_alias(self) -> None:
        w = LinksWidget.model_validate(
            {
                "type": "links",
                "link": [{"label": "Runbook", "url": "https://runbooks/x"}],
                "column": 9,
                "row": 3,
                "width": 4,
                "height": 1,
            }
        )
        assert w.links[0].label == "Runbook"

    def it_rejects_an_empty_url(self) -> None:
        with pytest.raises(ValidationError):
            Link(label="Runbook", url="")


class DescribeWidgetGridConstraints:
    def it_rejects_a_widget_outside_the_grid(self) -> None:
        with pytest.raises(ValidationError):
            NoteWidget(type="note", body="hi", column=8, row=1, width=6, height=1)

    def it_accepts_a_widget_filling_the_full_grid(self) -> None:
        w = NoteWidget(
            type="note",
            body="full",
            column=1,
            row=1,
            width=GRID_COLUMNS,
            height=1,
        )
        assert w.column + w.width - 1 == GRID_COLUMNS

    def it_rejects_zero_or_negative_dimensions(self) -> None:
        with pytest.raises(ValidationError):
            NoteWidget(type="note", body="hi", column=0, row=1, width=1, height=1)
        with pytest.raises(ValidationError):
            NoteWidget(type="note", body="hi", column=1, row=1, width=0, height=1)


class DescribeWidgetDiscriminator:
    def it_dispatches_to_the_correct_widget_subtype(self) -> None:
        w = _widget_adapter.validate_python(
            {
                "type": "chart",
                "sli": "checkout.api.avail",
                "range": "7d",
                "column": 1,
                "row": 1,
                "width": 6,
                "height": 2,
            }
        )
        assert isinstance(w, ChartWidget)

    def it_rejects_an_unknown_widget_type(self) -> None:
        with pytest.raises(ValidationError):
            _widget_adapter.validate_python(
                {
                    "type": "table",
                    "column": 1,
                    "row": 1,
                    "width": 1,
                    "height": 1,
                }
            )


class DescribeDashboard:
    def it_constructs_with_no_widgets(self) -> None:
        d = Dashboard(slug="overview", team="checkout", name="Overview")
        assert d.widgets == []

    def it_accepts_the_toml_singular_widget_alias(self) -> None:
        d = Dashboard.model_validate(
            {
                "slug": "overview",
                "team": "checkout",
                "name": "Overview",
                "widget": [
                    {
                        "type": "note",
                        "body": "hi",
                        "column": 1,
                        "row": 1,
                        "width": 4,
                        "height": 1,
                    }
                ],
            }
        )
        assert isinstance(d.widgets[0], NoteWidget)
