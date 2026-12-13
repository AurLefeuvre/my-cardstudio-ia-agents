"""Callbacks for the Text Agents"""

from typing import Any, Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse


def get_card_from_id(deck_metadata: dict[str, Any], card_id: str) -> dict[str, Any]:
    """Extract card from id"""
    if not card_id:
        return

    for card in deck_metadata.get("card_metadata", []):
        if card.get("card_id") == card_id:
            return card
    return


def inject_card_title(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    Inject current memory context for memory_compiler_agent
    """
    print("IN TITLE CALLBACK")
    deck_metadata = callback_context.state.get("deck_metadata")
    current_card_id = callback_context.state.get("current_card_id")
    if not deck_metadata or not llm_request.contents:
        return None

    # Extract current game memory (auto-detect level from current_card_id)
    if current_card_id:
        card_data = get_card_from_id(deck_metadata, current_card_id)
        if card_data:
            card_title = card_data.get("title", "")
            card_description = card_data.get("description", "")
        else:
            card_title = ""
            card_description = ""
    else:
        card_title = ""
        card_description = ""

    # Build memory context text
    card_context = f"""
    CARD TITLE:
    {card_title}

    CARD DESCRIPTION:
    {card_description}
    """
    print("CONTEXT", card_context)
    # Find the last user message and prepend memory context
    for content in reversed(llm_request.contents):
        if content.role == "user" and content.parts:
            # Get original message
            original_parts = list(content.parts)

            # Prepend memory context
            from google.genai.types import Part

            card_context_part = Part(text=card_context)
            content.parts = [card_context_part] + original_parts
            break

    return None
