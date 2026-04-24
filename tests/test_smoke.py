"""Scaffold smoke tests.

These are the minimum proof that the Django project boots: the app
registry loads, ``manage.py check`` passes, and the root URL conf
imports cleanly.
"""

from __future__ import annotations

from django.core.management import call_command

from project import urls


def test_manage_py_check_passes() -> None:
    call_command("check")


def test_root_urlconf_imports() -> None:
    assert urls.urlpatterns == []
