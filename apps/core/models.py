"""Abstract model mixins shared across domain apps.

* :class:`TimestampedModel` — ``created_at`` / ``updated_at`` audit
  timestamps. ``created_at`` is indexed for the apply-history surface
  that lands later.
* :class:`NamedSlugModel` — slug + human-readable name pair. The
  scoped-uniqueness rule (``UniqueConstraint(fields=["parent", "slug"])``)
  is declared on the concrete subclass; this mixin states only the
  field shape.

Audit-trail and append-only constraints land with PR-15.
"""

from __future__ import annotations

from django.db import models

from apps.core.slug import SlugField

NAME_MAX_LENGTH: int = 200


class TimestampedModel(models.Model):
    """Adds ``created_at`` and ``updated_at`` columns."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class NamedSlugModel(models.Model):
    """Adds a ``slug`` + ``name`` pair."""

    slug = SlugField()
    name = models.CharField(max_length=NAME_MAX_LENGTH)

    class Meta:
        abstract = True
