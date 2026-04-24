# OpenObjective — developer Makefile.
#
# Reconciler targets (`validate`, `diff`, `apply`) are introduced by the
# CLI/applier PRs; they deliberately do not exist in the scaffold.

.PHONY: help install sync fmt lint typecheck test check migrate runserver clean

help:
	@echo "OpenObjective — make targets:"
	@echo "  install     Sync dependencies via uv"
	@echo "  fmt         Format the codebase with ruff"
	@echo "  lint        Run ruff linting"
	@echo "  typecheck   Run mypy (non-blocking in v1)"
	@echo "  test        Run the pytest suite"
	@echo "  check       fmt (verify) + lint + test"
	@echo "  migrate     Apply Django migrations"
	@echo "  runserver   Start the Django dev server on :8000"
	@echo "  clean       Remove caches and build artefacts"

install sync:
	uv sync

fmt:
	uv run ruff format .

lint:
	uv run ruff check .
	uv run ruff format --check .

typecheck:
	uv run mypy .

test:
	uv run pytest

check: lint test

migrate:
	uv run python manage.py migrate

runserver:
	uv run python manage.py runserver 0.0.0.0:8000

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache .mypy_cache build dist *.egg-info
