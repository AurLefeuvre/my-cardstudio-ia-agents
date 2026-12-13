"""
DEV ONLY - Callback to initialize state for ADK Web testing
This callback does nothing in production (ENV=PRD)
"""

from typing import Any, Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse

from app.settings import settings

# Default test data - same structure as trigger_api.py
DEFAULT_DECK_METADATA = {
    "deck_id": "d30be2c5-0c00-4285-8417-38f941fc5e46",
    "name": "Candy War World",
    "description": "Epic war in a candy world",
    "date_creation": "2025-09-14T12:54:30.562Z",
    "rules": {
        "setup": [],
        "turn_structure": [],
        "win_conditions": [],
        "lose_conditions": [],
        "special_rules": [],
    },
    "mechanics": [{"name": "", "description": "", "applies_to": []}],
    "design_philosophy": "User prefer game like UNO",
    "user_email": "testuser@gmail.com",
    "card_metadata": [
        {
            "card_id": "0f9d41dd-daff-47f2-9fbc-8ab985b2feee",
            "title": "BUCHERON",
            "cardFamily": "Action",
            "description": "Collecte de Bois",
            "concept": "it is a ressource card with wood",
            "narrative": "",
            "mechanics_link": "",
            "related_cards": [""],
            "templateCard": "Candy2.png",
            "hueShift": 152,
            "saturationScale": 0.7,
            "titleColor": "#e77474",
            "cardFamilyColor": "#e77474",
            "textColor": "#f57575",
            "customElements": [],
        }
    ],
}

DEFAULT_USER_MEMORY = {"user_context": "", "preferences": ["UNO game", "deck building games"]}

DEFAULT_TEMPLATE_CONFIG = {
    "template_name": "Candy2.png",
    "template_id": "c3824f24-9ce4-4d19-b6da-f6a8675b5b2c",
    "description": "fantasy",
    "recommended_tokens": [""],
    "description_zone_brightness": "light",
    "title_zone_brightness": "light",
    "family_zone_brightness": "light",
    "is_possible_to_add_custom_element_in_description_zone": True,
}

DEFAULT_CARD_ID = "0f9d41dd-daff-47f2-9fbc-8ab985b2feee"


def get_card_metadata(deck_metadata: dict[str, Any], card_id: str) -> dict[str, Any]:
    """Get card from deck metadata"""
    for card in deck_metadata.get("card_metadata", []):
        if card.get("card_id") == card_id:
            return card
    # Return empty defaults if not found
    return {
        "title": "",
        "cardFamily": "",
        "hueShift": 0,
        "titleColor": "#000000",
        "cardFamilyColor": "#000000",
        "textColor": "#000000",
        "description": "",
    }


def init_dev_state_callback(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    DEV ONLY - Initialize state with default values for ADK Web testing.
    Does NOTHING in production (ENV=PRD).
    """
    # Skip in production
    if settings.is_prod:
        return None

    # Skip if state already initialized (by main.py API flow)
    if callback_context.state.get("deck_metadata"):
        return None

    print("🔧 [DEV] Initializing state with default values for ADK Web...")

    # Apply transformations identical to main.py
    deck_metadata = DEFAULT_DECK_METADATA
    user_memory = DEFAULT_USER_MEMORY
    template_config = DEFAULT_TEMPLATE_CONFIG
    current_card_id = DEFAULT_CARD_ID

    current_card_metadata = get_card_metadata(deck_metadata, current_card_id)

    # Build initial state (same as main.py lines 140-161)
    callback_context.state["deck_metadata"] = deck_metadata
    callback_context.state["current_card_id"] = current_card_id
    callback_context.state["user_memory"] = user_memory
    callback_context.state["is_deck_modified"] = False
    callback_context.state["is_user_modified"] = False
    callback_context.state["has_face_base64"] = False
    callback_context.state["template_config"] = template_config

    # Flatten current card metadata
    callback_context.state["current_card_metadata_title"] = current_card_metadata.get("title", "")
    callback_context.state["current_card_metadata_cardFamily"] = current_card_metadata.get(
        "cardFamily", ""
    )
    callback_context.state["current_card_metadata_hueShift"] = current_card_metadata.get(
        "hueShift", 0
    )
    callback_context.state["current_card_metadata_titleColor"] = current_card_metadata.get(
        "titleColor", "#000000"
    )
    callback_context.state["current_card_metadata_cardFamilyColor"] = current_card_metadata.get(
        "cardFamilyColor", "#000000"
    )
    callback_context.state["current_card_metadata_textColor"] = current_card_metadata.get(
        "textColor", "#000000"
    )
    callback_context.state["current_card_metadata_description"] = current_card_metadata.get(
        "description", ""
    )

    # Flatten template config
    callback_context.state["template_config_description"] = template_config["description"]
    callback_context.state["template_config_recommended_tokens"] = template_config[
        "recommended_tokens"
    ]
    callback_context.state["template_config_description_zone_brightness"] = template_config[
        "description_zone_brightness"
    ]
    callback_context.state["template_config_title_zone_brightness"] = template_config[
        "title_zone_brightness"
    ]
    callback_context.state["template_config_family_zone_brightness"] = template_config[
        "family_zone_brightness"
    ]
    callback_context.state[
        "template_config_is_possible_to_add_custom_element_in_description_zone"
    ] = template_config["is_possible_to_add_custom_element_in_description_zone"]

    print("✅ [DEV] State initialized successfully")

    return None
