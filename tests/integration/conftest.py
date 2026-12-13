"""
Shared fixtures for tests/integration.

Ensures a local instance of the API is reachable for the whole test session:
reuses one that's already running at API_URL, otherwise starts one as a
subprocess and tears it down when the session ends.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(Path(__file__).resolve().parent / ".env")

API_HOST = "127.0.0.1"
API_PORT = os.getenv("API_PORT", "5000")
API_URL = os.getenv("API_URL", f"http://{API_HOST}:{API_PORT}")
API_TOKEN = os.getenv("API_CARD_ASSISTANT_TOKEN", "montoken")
STARTUP_TIMEOUT_SECONDS = 120  # cold start loads google-adk/Vertex clients, can be slow


def _api_is_up() -> bool:
    try:
        requests.get(f"{API_URL}/docs", timeout=1)
        return True
    except requests.exceptions.ConnectionError:
        return False


@pytest.fixture(scope="session", autouse=True)
def _ensure_api_running():
    """Start the API for the test session if nothing answers at API_URL yet."""
    if _api_is_up():
        yield
        return

    # PYTHONUTF8: the app logs emoji (e.g. "✅ Card updated"); without this, a
    # subprocess inheriting a non-UTF-8 console codepage crashes requests on print().
    env = {**os.environ, "PYTHONUTF8": "1"}
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", API_HOST, "--port", API_PORT],
        cwd=PROJECT_ROOT,
        env=env,
    )

    def _shutdown():
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()

    try:
        deadline = time.time() + STARTUP_TIMEOUT_SECONDS
        while time.time() < deadline:
            if process.poll() is not None:
                raise RuntimeError(f"API process exited early with code {process.returncode}")
            if _api_is_up():
                break
            time.sleep(0.5)
        else:
            _shutdown()
            pytest.exit(
                f"API did not start within {STARTUP_TIMEOUT_SECONDS}s on {API_URL}", returncode=1
            )

        yield
    finally:
        _shutdown()


@pytest.fixture(scope="session")
def api_url() -> str:
    return API_URL


@pytest.fixture(scope="session")
def api_token() -> str:
    return API_TOKEN
