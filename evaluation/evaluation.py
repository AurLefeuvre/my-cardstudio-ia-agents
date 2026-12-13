"""Scores the router agent's traces with Vertex AI Evaluation."""

import asyncio
import logging
import sys

import pandas as pd
import vertexai
from vertexai.preview import evaluation as vertex_eval

from app.settings import settings
from evaluation.runner import load_eval_cases, run_eval_case

logger = logging.getLogger(__name__)

THRESHOLDS = {
    "trajectory_exact_match": 0.8,
    "trajectory_precision": 0.8,
    "trajectory_recall": 0.8,
}


async def _collect_traces() -> list[dict]:
    return [await run_eval_case(case) for case in load_eval_cases()]


def run_evaluation() -> bool:
    if not settings.google_cloud_project:
        logger.error("GOOGLE_CLOUD_PROJECT is not set - cannot run the Vertex AI evaluation.")
        return False

    vertexai.init(project=settings.google_cloud_project, location=settings.google_cloud_location)

    logger.info("Running the router agent for each eval case...")
    dataset = pd.DataFrame(asyncio.run(_collect_traces()))

    eval_task = vertex_eval.EvalTask(dataset=dataset, metrics=list(THRESHOLDS))
    result = eval_task.evaluate()

    passed = True
    for metric, threshold in THRESHOLDS.items():
        score = result.summary_metrics.get(f"{metric}/mean")
        ok = score is not None and score >= threshold
        passed = passed and ok
        score_text = f"{score:.2f}" if score is not None else "n/a"
        logger.info(
            "[%s] %s: %s (threshold %s)", "OK" if ok else "FAIL", metric, score_text, threshold
        )

    if not passed:
        columns = ["eval_id", "predicted_trajectory", "reference_trajectory"]
        logger.info("Per-case trajectories:\n%s", result.metrics_table[columns].to_string())

    return passed


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
    return 0 if run_evaluation() else 1


if __name__ == "__main__":
    sys.exit(main())
