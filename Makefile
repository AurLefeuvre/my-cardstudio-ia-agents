.PHONY: install lint format test test-unit test-integration eval run precommit-install precommit secrets-scan

install:
	uv sync --group dev

lint:
	uv run ruff check app tests evaluation

format:
	uv run ruff format app tests evaluation

test:
	uv run pytest

test-unit:
	uv run pytest tests/unit -v

test-integration:
	uv run pytest tests/integration -v --no-cov

# Costs real API calls - needs GEMINI_API_KEY and GOOGLE_CLOUD_PROJECT.
eval:
	uv run python -m evaluation.evaluation

run:
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

precommit-install:
	uv run pre-commit install

precommit:
	uv run pre-commit run --all-files

secrets-scan:
	gitleaks detect --source=. --no-banner --redact
