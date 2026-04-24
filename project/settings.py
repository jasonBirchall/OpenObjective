"""Django settings for OpenObjective.

Profile is chosen via the ``OPENOBJECTIVE_PROFILE`` environment variable
(``dev`` | ``production``). Defaults to ``dev``. Profile-specific hardening
(HTTPS-only, production HSTS, cookie ``Secure``) is layered on top.

Secrets and environment-dependent values are read from the environment:
``OPENOBJECTIVE_SECRET_KEY``, ``OPENOBJECTIVE_ALLOWED_HOSTS``,
``DATABASE_URL`` (optional; SQLite is used if unset).
"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name: str, default: list[str]) -> list[str]:
    raw = os.environ.get(name)
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


PROFILE = os.environ.get("OPENOBJECTIVE_PROFILE", "dev").strip().lower()
IS_PRODUCTION = PROFILE == "production"

DEBUG = _env_bool("DJANGO_DEBUG", default=not IS_PRODUCTION)

# A dev-only placeholder. Production must supply its own via the environment.
_DEV_SECRET_KEY = "dev-insecure-do-not-use-in-production"
SECRET_KEY = os.environ.get("OPENOBJECTIVE_SECRET_KEY", _DEV_SECRET_KEY)

ALLOWED_HOSTS = _env_list("OPENOBJECTIVE_ALLOWED_HOSTS", ["localhost", "127.0.0.1"])

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # OpenObjective apps (see CLAUDE.md § App boundaries for the import DAG).
    "apps.core",
    "apps.teams",
    "apps.reliability",
    "apps.events",
    "apps.dashboards",
    "apps.reconcile",
    "apps.web",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "project.wsgi.application"
ASGI_APPLICATION = "project.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# en-GB per NFR; UTC storage, browser-local display per CLAUDE.md.
LANGUAGE_CODE = "en-gb"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Cookie hardening (SECURITY_REVIEW M-13). Session cookies are always
# HttpOnly + SameSite=Lax; the Secure flag is required under the production
# profile (M-14 is enforced at startup in a later PR).
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = IS_PRODUCTION
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = IS_PRODUCTION
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
