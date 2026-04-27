"""User entity (SPEC §6).

Users are declared at the bundle's top level. ``is_platform_admin``
mutation is gated by the reconciler's authorisation policy, not by the
schema (SECURITY_REVIEW M-51): a team-scoped apply key may submit a
TOML containing ``is_platform_admin = true`` and the schema will
accept it; the *applier* will refuse the mutation.
"""

from __future__ import annotations

from schema._base import SchemaModel
from schema._types import Email, Slug


class User(SchemaModel):
    slug: Slug
    name: str
    email: Email
    is_platform_admin: bool = False
