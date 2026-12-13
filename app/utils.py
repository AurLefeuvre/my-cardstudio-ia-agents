"""Utils for formatting conversation history for agent"""

from typing import Any

from app.guardrails.input_message_guardrails import sanitize_user_input  # type: ignore
from app.schemas.api_schemas import Message


def get_card_metadata(deck_metadata: dict[str, Any], card_id: str) -> dict[str, Any] | None:
    """Get card from deck metadata"""
    for card in deck_metadata.get("card_metadata", []):
        if card.get("card_id") == card_id:
            return card
    return None


def format_conversation_for_agent(
    messages: list[Message],
    message_context: str,
    message_run_button: str,
    user_name: str,
    max_history: int = 10,
    have_face_base64: bool = False,
    ask_create_rules: bool = False,
) -> str:
    """Format conversation history for agent"""
    # Sanitize user messages
    sanitized_messages = [
        Message(
            role=msg.role,
            content=sanitize_user_input(msg.content) if msg.role == "user" else msg.content,
        )
        for msg in messages
    ]
    formatted_parts = []

    if ask_create_rules:
        formatted_parts.append("ASK CREATE RULES: True")
    else:
        formatted_parts.append("ASK CREATE RULES: False")

    if "image" in message_run_button:
        formatted_parts.append("IMAGE_GENERATION_REQUEST: True")

    if have_face_base64:
        formatted_parts.append("HAVE FACE IMAGE TO ANALYZE if IMAGE GENERATION REQUEST: True")
    else:
        formatted_parts.append("HAVE FACE IMAGE TO ANALYZE if IMAGE GENERATION REQUEST: False")

    if not sanitized_messages:
        return "\n".join(formatted_parts) if formatted_parts else ""

    formatted_parts.append(f"USER NAME: {user_name}")

    total_messages = len(sanitized_messages)
    if total_messages == 1:
        current_message = sanitized_messages[0].content
        formatted_parts.append(f"CURRENT QUESTION: {current_message}")
    else:
        history_start = max(0, total_messages - max_history - 1)
        history_messages = sanitized_messages[history_start:-1]

        if history_messages:
            history_parts = []
            for msg in history_messages:
                history_parts.append(f"{msg.role.upper()}: {msg.content}")
            formatted_parts.append("CONVERSATION HISTORY:\n" + "\n".join(history_parts))

        current_message = sanitized_messages[-1].content
        formatted_parts.append(f"CURRENT QUESTION: {current_message}")

    return "\n".join(formatted_parts)
