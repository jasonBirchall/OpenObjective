"""HTTP error envelope per SPEC §8.4 and SECURITY_REVIEW M-37.

Errors are serialised as ``{"error": {"code", "message", "details"}}``.

* ``code`` — stable, snake_case identifier the caller may match on.
* ``message`` — human-readable sentence intended for end-users.
* ``details`` — structured, **whitelisted** context. Stack traces, SQL
  fragments, and DB-constraint text never appear here (they belong in
  server logs only). The whitelist of permitted keys lands with PR-26;
  this module declares the wire shape and provides the rendering helper.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ErrorEnvelope:
    """A renderable error envelope."""

    code: str
    message: str
    details: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Defensively copy at construction so a caller mutating the
        # original mapping cannot retroactively change a rendered envelope.
        object.__setattr__(self, "details", dict(self.details))

    def to_dict(self) -> dict[str, Any]:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": dict(self.details),
            }
        }


def render_error(
    code: str,
    message: str,
    details: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build an error envelope dict directly."""
    return ErrorEnvelope(code=code, message=message, details=details or {}).to_dict()
