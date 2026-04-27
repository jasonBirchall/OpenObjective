"""Test helpers shared across app test suites.

Currently exposes process-scoped unique-value generators. Subsequent PRs
will accrete factory helpers here as concrete models land.
"""

from __future__ import annotations

import itertools

_counter = itertools.count(1)


def unique_slug(prefix: str = "test") -> str:
    """Return a slug not previously returned by this process.

    The result is a valid kernel slug per
    :func:`apps.core.slug.validate_slug`.
    """
    return f"{prefix}-{next(_counter)}"


def unique_name(prefix: str = "Test Object") -> str:
    """Return a human-readable name unique within this process."""
    return f"{prefix} {next(_counter)}"
