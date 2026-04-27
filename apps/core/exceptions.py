"""Kernel-level exception types.

Domain apps raise these from validators, parsers, and helpers in
``apps.core``. Translation to HTTP status codes happens in adapters
(``apps.web``), never here.
"""

from __future__ import annotations


class CoreError(Exception):
    """Base class for kernel errors raised by ``apps.core``."""


class InvalidSlugError(CoreError):
    """Raised when a value fails slug validation (SPEC §6.1)."""


class InvalidDurationError(CoreError):
    """Raised when a duration string cannot be parsed (SPEC §6.1)."""
