"""Slug type — lowercase ASCII, hyphen-separated, length-bounded.

Per SPEC §6.1, slugs identify declared entities and must be unique
within their parent scope. Within-scope uniqueness is enforced by the
concrete model (typically via ``UniqueConstraint``); this module is
responsible for the *value* rules only.

Public surface:

* :data:`SLUG_MAX_LENGTH` — the upper bound on slug length.
* :func:`validate_slug` — pure-Python validator raising
  :class:`~apps.core.exceptions.InvalidSlugError`.
* :class:`SlugField` — Django ``CharField`` subclass with sensible
  defaults and the regex validator wired in.
"""

from __future__ import annotations

import re
from typing import Any, ClassVar, Final

from django.core.validators import RegexValidator
from django.db import models

from apps.core.exceptions import InvalidSlugError

SLUG_MAX_LENGTH: Final[int] = 64

SLUG_PATTERN: Final[re.Pattern[str]] = re.compile(r"\A[a-z0-9]+(?:-[a-z0-9]+)*\Z")

_SLUG_HELP: Final[str] = (
    "Slug must be lowercase ASCII, hyphen-separated, with no leading, "
    "trailing, or consecutive hyphens (e.g. 'checkout-api')."
)


def validate_slug(value: str) -> None:
    """Validate that ``value`` is a slug.

    Raises :class:`~apps.core.exceptions.InvalidSlugError` on any failure.
    """
    if not isinstance(value, str):
        raise InvalidSlugError("Slug must be a string.")
    if not value:
        raise InvalidSlugError("Slug must not be empty.")
    if len(value) > SLUG_MAX_LENGTH:
        raise InvalidSlugError(
            f"Slug must be at most {SLUG_MAX_LENGTH} characters; got {len(value)}."
        )
    if not SLUG_PATTERN.match(value):
        raise InvalidSlugError(_SLUG_HELP)


slug_django_validator: Final[RegexValidator] = RegexValidator(
    regex=SLUG_PATTERN,
    message=_SLUG_HELP,
)


class SlugField(models.CharField):
    """Django ``CharField`` with kernel slug validation.

    Defaults: ``max_length = SLUG_MAX_LENGTH``, ``db_index = True``.
    Both can be overridden per-instance via constructor kwargs.
    """

    description = "Lowercase-ASCII, hyphen-separated slug"
    default_validators: ClassVar[list[RegexValidator]] = [slug_django_validator]

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault("max_length", SLUG_MAX_LENGTH)
        kwargs.setdefault("db_index", True)
        super().__init__(*args, **kwargs)
