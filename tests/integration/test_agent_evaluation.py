"""Wires evaluation/evaluation.py into `make test-integration`."""

import pytest

from app.settings import settings
from evaluation.evaluation import run_evaluation

pytestmark = pytest.mark.integration


def test_agent_trace_evaluation():
    if not settings.google_cloud_project:
        pytest.skip("GOOGLE_CLOUD_PROJECT is not set - skipping agent trace evaluation.")

    assert run_evaluation(), "Agent trace evaluation failed - see output above for details."
