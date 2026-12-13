"""Callback to clean LLM JSON responses after model completes"""

import json
import re
from copy import deepcopy
from typing import Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse
from google.genai import types


def extract_json_from_text(text: str) -> str:
    """
    Extract pure JSON from text that may contain markdown or prose.
    Returns the cleaned JSON string.
    """
    text = text.strip()

    # Remove markdown code blocks
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"```\s*$", "", text, flags=re.MULTILINE)
    text = text.strip()

    # Find the JSON object boundaries
    first_brace = text.find("{")
    last_brace = text.rfind("}")

    if first_brace == -1 or last_brace == -1 or last_brace <= first_brace:
        raise ValueError("No valid JSON object found in response")

    json_str = text[first_brace : last_brace + 1]

    # Validate it's actually JSON
    json.loads(json_str)  # This will raise if invalid

    return json_str


def clean_json_output_callback_agent(
    callback_context: CallbackContext, llm_response: LlmResponse
) -> Optional[LlmResponse]:
    """
    Clean the model's output by extracting pure JSON from markdown/prose.
    This runs AFTER the model generates content but BEFORE Pydantic validation.

    Args:
        callback_context: Context with agent name, invocation, and session state
        llm_response: The raw response from the LLM

    Returns:
        Modified LlmResponse with cleaned JSON, or None to use original
    """

    agent_name = callback_context.agent_name
    print(f"\n[After Model Callback] Agent '{agent_name}' - Cleaning JSON output")

    # --- Inspection ---
    if not llm_response.content or not llm_response.content.parts:
        print("[Callback] No content in response")
        return None

    first_part = llm_response.content.parts[0]

    # Check if it's a function call (tool use) - don't modify those
    if first_part.function_call:
        print("[Callback] Response contains function call - skipping")
        return None

    # Check if it's text content
    if not first_part.text:
        print("[Callback] No text content in response")
        return None

    original_text = first_part.text
    print(f"[Callback] Original response preview: '{original_text[:150]}...'")

    # Check if it's already valid JSON (no cleaning needed)
    try:
        json.loads(original_text)
        print("[Callback] ✓ Already valid JSON - no cleaning needed")
        return None  # Use original
    except json.JSONDecodeError:
        print("[Callback] ⚠️ Invalid JSON detected - attempting to clean")

    # --- Modification: Extract and clean JSON ---
    try:
        cleaned_json_str = extract_json_from_text(original_text)

        print("[Callback] ✅ Successfully extracted JSON")
        print(f"[Callback]    Original length: {len(original_text)} chars")
        print(f"[Callback]    Cleaned length: {len(cleaned_json_str)} chars")
        print(f"[Callback]    Cleaned preview: '{cleaned_json_str[:150]}...'")

        # Create a NEW LlmResponse with cleaned JSON
        modified_parts = [deepcopy(part) for part in llm_response.content.parts]
        modified_parts[0].text = cleaned_json_str  # Replace with cleaned JSON

        new_response = LlmResponse(
            content=types.Content(role="model", parts=modified_parts),
            grounding_metadata=llm_response.grounding_metadata,
            # Copy other fields if they exist
            error_message=llm_response.error_message
            if hasattr(llm_response, "error_message")
            else None,
        )

        return new_response  # Return modified response

    except (ValueError, json.JSONDecodeError) as e:
        print(f"[Callback] ❌ Failed to extract valid JSON: {e}")
        print(f"[Callback]    Problematic text: {original_text[:300]}...")
        # Return None to let the original error propagate to Pydantic
        return None
