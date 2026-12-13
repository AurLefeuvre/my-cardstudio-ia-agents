"""Runs evalset cases through the real router agent and captures their trace."""

import base64
import json
from pathlib import Path
from typing import Any

from app.main import run_agent
from app.schemas.api_schemas import Message

EVALUATION_DIR = Path(__file__).parent
EVALSET_DIR = EVALUATION_DIR / "evalset"
FIXTURES_DIR = EVALUATION_DIR / "fixtures"
INPUT_IMAGE_DIR = EVALUATION_DIR.parent / "tests" / "input_image_tests"


def load_eval_cases() -> list[dict[str, Any]]:
    return [
        json.loads(path.read_text(encoding="utf-8")) for path in sorted(EVALSET_DIR.glob("*.json"))
    ]


def _load_fixture(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES_DIR / f"{name}.json").read_text(encoding="utf-8"))


def _encode_image(filename: str | None) -> str | None:
    if not filename:
        return None
    return base64.b64encode((INPUT_IMAGE_DIR / filename).read_bytes()).decode("utf-8")


async def run_eval_case(eval_case: dict[str, Any]) -> dict[str, Any]:
    fixture = _load_fixture(eval_case.get("fixture", "default_deck"))
    eval_input = eval_case["input"]
    expected = eval_case.get("expected", {})

    messages = [Message(**m) for m in eval_input["messages"]]

    result = await run_agent(
        messages=messages,
        message_context=eval_input["message_context"],
        message_run_button=eval_input["message_run_button"],
        ask_create_rules=eval_input.get("ask_create_rules", False),
        deck_metadata=fixture["deck_metadata"],
        user_memory=fixture.get("user_memory", {}),
        user_name=eval_input.get("user_firstname", "User"),
        current_card_id=eval_input["current_card_id"],
        current_card_base64=_encode_image(eval_input.get("current_card_image")),
        face_base64=_encode_image(eval_input.get("face_image")),
        max_history=eval_input.get("max_history", 10),
        template_config=fixture["template_config"],
    )

    tracking = result.get("_tracking", {})
    prompt = next((m.content for m in reversed(messages) if m.role == "user"), "")
    predicted_trajectory = [
        {
            "tool_name": call["function"],
            "tool_input": json.loads(call["args"]) if call["args"] else {},
        }
        for call in tracking.get("function_calls", [])
    ]

    return {
        "eval_id": eval_case["eval_id"],
        "prompt": prompt,
        "response": result.get("response", ""),
        "predicted_trajectory": predicted_trajectory,
        "agents_called": tracking.get("agents_called", []),
        "reference_trajectory": expected.get("reference_trajectory", []),
        "reference": expected.get("reference_response", ""),
    }
