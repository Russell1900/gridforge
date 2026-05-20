.PHONY: install test format lint check clean

install:
	poetry install

test:
	poetry run pytest

format:
	poetry run black src tests

format-check:
	poetry run black --check --diff src tests

lint:
	poetry run flake8 src tests

check: format-check lint test

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete
	find . -type f -name '*.pyo' -delete
	rm -rf .pytest_cache .mypy_cache
