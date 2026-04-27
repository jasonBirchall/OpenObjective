"""Base model class shared by every schema entity.

Configures strict validation: unknown TOML fields raise rather than
being silently dropped, which gives authors fast feedback on typos.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class SchemaModel(BaseModel):
    """Common Pydantic configuration for every schema entity."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        frozen=True,
        str_strip_whitespace=False,
    )
