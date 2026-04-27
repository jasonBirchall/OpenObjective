"""Team, Membership, and APIToken entities (SPEC §6).

Memberships and API tokens are declared as nested arrays under their
owning team in TOML (``[[team.member]]``, ``[[team.api_token]]``).
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from schema._base import SchemaModel
from schema._types import Slug, UserRef


class Membership(SchemaModel):
    user: UserRef
    role: Literal["member"] = "member"


class APIToken(SchemaModel):
    """API token *metadata*. The secret is platform-minted on apply.

    Per SECURITY_REVIEW M-10/M-11/M-12, no token plaintext appears in
    TOML at any point. The schema therefore exposes no field that could
    carry a secret — only the slug and a human-readable description.
    """

    slug: Slug
    description: str = ""


class Team(SchemaModel):
    slug: Slug
    name: str
    description: str = ""
    members: list[Membership] = Field(default_factory=list, alias="member")
    api_tokens: list[APIToken] = Field(default_factory=list, alias="api_token")
