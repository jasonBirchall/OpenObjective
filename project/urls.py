"""Root URL configuration.

App-level URL includes are wired in by the PRs that introduce them; the
scaffold deliberately exposes no routes of its own.
"""

from django.urls import URLPattern, URLResolver

urlpatterns: list[URLPattern | URLResolver] = []
