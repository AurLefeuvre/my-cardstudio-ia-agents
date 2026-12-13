"""Callbacks for the Image Agents"""

import json
from typing import Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse

from app.utils import get_card_metadata


def inject_currentcardimage_to_modelrequest(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """Add current card image to LLM request for"""

    current_card = callback_context.state.get("current_card_base64")
    if not current_card or not llm_request.contents:
        return None

    # Find the last user message and add it the current_card image. The next query will run with image.
    for content in reversed(llm_request.contents):
        if content.role == "user":
            content.parts = list(content.parts or []) + [current_card]
            break

    return None


def inject_faceimage_to_modelrequest(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """Add face image to LLM request for FaceImageAnalysisAgent"""

    if callback_context.agent_name != "FaceImageAnalysisAgent":
        return None
    face_image = callback_context.state.get("input_face_base64")
    if not face_image or not llm_request.contents:
        return None

    # Find the last user message and add it the face image. The next query will run with image.
    for content in reversed(llm_request.contents):
        if content.role == "user":
            content.parts = list(content.parts or []) + [face_image]
            break

    return None


def inject_card_image_and_metadata_to_modelrequest(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """Add card image and metadata to LLM request for CardModificationAgent"""

    print("INJECT CARD IMAGE AND METADATA TO MODELREQUEST")
    if callback_context.agent_name != "CardModificationAgent":
        return None
    card_image = callback_context.state.get("current_card_base64")

    deck_metadata = callback_context.state.get("deck_metadata")
    current_card_id = callback_context.state.get("current_card_id")
    current_card_metadata = get_card_metadata(deck_metadata, current_card_id)

    # Find the last user message and add the card image and metadata
    for content in reversed(llm_request.contents):
        if content.role == "user":
            # Format metadata as JSON string
            from google.genai import types

            metadata_text = f"CURRENT CARD METADATA: {json.dumps(current_card_metadata, indent=2)}"

            # Add parts to the user message
            content.parts = list(content.parts or []) + [types.Part(text=metadata_text), card_image]
            break

    return None
