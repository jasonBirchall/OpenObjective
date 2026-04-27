"""Dashboard, Widget, and Link entities (SPEC §6).

Widgets form a discriminated union on the ``type`` field. The grid is
12 columns wide (SPEC §6.1); per-widget shape is enforced here, but
*overlap* between widgets is left to the validator (PR-16, M-29) since
overlap detection must consolidate widgets across multiple TOML files
declaring the same dashboard.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from schema._base import SchemaModel
from schema._types import Duration, SLIRef, SLORef, Slug, TeamRef

GRID_COLUMNS = 12


class _WidgetCommon(SchemaModel):
    column: int = Field(ge=1, le=GRID_COLUMNS)
    row: int = Field(ge=1)
    width: int = Field(ge=1, le=GRID_COLUMNS)
    height: int = Field(ge=1)


def _check_fits_grid(widget: _WidgetCommon) -> None:
    if widget.column + widget.width - 1 > GRID_COLUMNS:
        raise ValueError(
            f"Widget at column={widget.column} width={widget.width} extends past "
            f"the {GRID_COLUMNS}-column grid."
        )


class SLOCardWidget(_WidgetCommon):
    type: Literal["slo_card"]
    slo: SLORef

    def model_post_init(self, _context: object, /) -> None:
        _check_fits_grid(self)


class ChartWidget(_WidgetCommon):
    type: Literal["chart"]
    sli: SLIRef
    range: Duration

    def model_post_init(self, _context: object, /) -> None:
        _check_fits_grid(self)


class NoteWidget(_WidgetCommon):
    type: Literal["note"]
    body: str

    def model_post_init(self, _context: object, /) -> None:
        _check_fits_grid(self)


class Link(SchemaModel):
    label: str
    url: str = Field(min_length=1)


class LinksWidget(_WidgetCommon):
    type: Literal["links"]
    links: list[Link] = Field(default_factory=list, alias="link")

    def model_post_init(self, _context: object, /) -> None:
        _check_fits_grid(self)


Widget = Annotated[
    SLOCardWidget | ChartWidget | NoteWidget | LinksWidget,
    Field(discriminator="type"),
]
"""Discriminated union over the four v1 widget types."""


class Dashboard(SchemaModel):
    slug: Slug
    team: TeamRef
    name: str
    description: str = ""
    widgets: list[Widget] = Field(default_factory=list, alias="widget")
