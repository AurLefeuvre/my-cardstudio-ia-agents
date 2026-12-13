"""
Integration tests that hit a locally running instance of the API over HTTP.

Requirements:
  - tests/integration/.env must set API_CARD_ASSISTANT_TOKEN to match the server's auth token
  - Run with: make test-integration (or: pytest tests/integration/test_trigger_api.py -vv)

The API itself doesn't need to be started manually: see the `_ensure_api_running`
fixture in conftest.py, which reuses an already-running instance or starts one.
"""

import base64
import json
import os

import pytest
import requests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_IMAGE_FOLDER = os.path.join(SCRIPT_DIR, "..", "input_image_tests")

pytestmark = pytest.mark.integration


def encode_image_to_base64(input_folder: str, filename: str) -> str | None:
    """Convert an image file to a base64 string. Returns None if not found."""
    image_path = os.path.join(input_folder, filename)
    if not os.path.exists(image_path):
        return None
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def build_deck_metadata() -> dict:
    """Build a sample deck metadata payload matching the production schema."""
    return {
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
                "card_id": "d8d213f0-c7c8-4222-bd79-9cecbd3b4756",
                "title": "Candysore",
                "description": "Fire elements",
                "concept": "",
                "narrative": "",
                "mechanics_link": "",
                "related_cards": [""],
                "creator": "",
                "image_url": "/api/image/serve?path=mypathd79-9cecbd3b4756.png",
                "high_res_url": "/api/image/serve?path=mypath2-bd79-9cecbd3b4756.png",
                "low_res_url": "/api/image/serve?path=mypathc7c8-4222-bd79-9cecbd3b4756.png",
                "background_image_url": "/api/image/serve?path=mypath.png",
                "date_created": "2025-09-20T19:23:11.322Z",
                "date_updated": "2025-09-21T03:48:02.134Z",
                "picture": "/api/image/serve?path=mypath.png",
                "pictureX": 0,
                "pictureY": 0,
                "pictureZoom": 1,
                "pictureScale": 1,
                "titleColor": "#ff7070",
                "textColor": "#ae7575",
                "titleX": 0,
                "titleY": 4,
                "titleFontSize": 76,
                "descriptionX": 0,
                "descriptionY": -42,
                "descriptionFontSize": 106,
                "templateCard": "Candy2.png",
                "hueShift": 30,
                "saturationScale": 1,
                "customElements": [
                    {
                        "y": 95,
                        "scale": 1.15,
                        "overlayColor": "#ffffff",
                        "type": "image",
                        "id": "jvko0dl",
                        "overlayText": "1",
                        "category": "Tokens",
                        "src": "/card-resources/elements/Tokens/image4.png",
                        "overlaySize": 74,
                        "overlayBold": True,
                        "saturationScale": 1,
                        "elementName": "4",
                        "hueShift": 15,
                        "x": 1113,
                        "opacity": 1,
                    }
                ],
            },
            {
                "card_id": "c3824f24-9ce4-4d19-b6da-f6a8675b5b2c",
                "title": "EPEE",
                "description": "Attaque croisée",
                "concept": "",
                "narrative": "",
                "mechanics_link": "",
                "related_cards": [""],
                "creator": "",
                "image_url": "/api/image/serve?path=mypath.png",
                "high_res_url": "/api/image/serve?path=mypath.png",
                "low_res_url": "/api/image/serve?path=mypath.png",
                "background_image_url": "/api/image/serve?path=mypath.png",
                "date_created": "2025-09-21T03:53:10.122Z",
                "date_updated": "2025-09-21T04:05:32.319Z",
                "picture": "/api/image/serve?path=mypath.png",
                "pictureX": 0,
                "pictureY": 0,
                "pictureZoom": 1,
                "pictureScale": 1,
                "titleColor": "#e77474",
                "textColor": "#f57575",
                "titleX": 0,
                "titleY": 0,
                "titleFontSize": 64,
                "descriptionX": 0,
                "descriptionY": -22,
                "descriptionFontSize": 96,
                "templateCard": "Candy2.png",
                "hueShift": 0,
                "saturationScale": 1,
                "customElements": [
                    {
                        "id": "ppevzhx",
                        "type": "image",
                        "x": 557,
                        "y": 1580,
                        "src": "/card-resources/elements/Objects/7.png",
                        "scale": 1.8,
                        "opacity": 1,
                        "overlaySize": 48,
                        "overlayColor": "#2a2828",
                        "hueShift": 0,
                        "saturationScale": 1,
                        "category": "Tokens",
                        "overlayText": "4",
                        "overlayBold": True,
                        "elementName": "7",
                    },
                ],
            },
            {
                "card_id": "0f9d41dd-daff-47f2-9fbc-8ab985b2feee",
                "title": "BUCHERON",
                "cardFamily": "Action",
                "description": "Collecte de Bois",
                "concept": "it is a ressource card with wood",
                "narrative": "",
                "mechanics_link": "",
                "related_cards": [""],
                "creator": "",
                "image_url": "/api/image/mypat.png",
                "high_res_url": "/api/image/mypath.png",
                "low_res_url": "/api/image/mypath.png",
                "background_image_url": "/api/image/serve?path=-mypath.png",
                "date_created": "2025-09-21T06:30:49.145Z",
                "picture": "mypath.png",
                "pictureX": 0,
                "pictureY": 0,
                "pictureZoom": 1,
                "pictureScale": 1,
                "titleColor": "#e77474",
                "cardFamilyColor": "#e77474",
                "textColor": "#f57575",
                "titleX": 0,
                "titleY": 0,
                "titleFontSize": 64,
                "descriptionX": 0,
                "descriptionY": -22,
                "descriptionFontSize": 96,
                "templateCard": "Candy2.png",
                "hueShift": 152,
                "saturationScale": 0.7,
                "customElements": [
                    {
                        "id": "177qygf",
                        "type": "image",
                        "x": 1094,
                        "y": 96,
                        "src": "/card-resources/elements/Tokens/4.png",
                        "scale": 1.25,
                        "opacity": 1,
                        "overlaySize": 51,
                        "overlayColor": "#ffffff",
                        "hueShift": 0,
                        "saturationScale": 1,
                        "category": "Tokens",
                        "overlayText": "2",
                        "overlayBold": True,
                        "elementName": "4",
                    },
                    {
                        "id": "i0o7g2f",
                        "type": "image",
                        "x": 524,
                        "y": 1569,
                        "src": "/card-resources/elements/Resources/imfze1515415.png",
                        "scale": 1.8,
                        "opacity": 1,
                        "overlaySize": 95,
                        "overlayColor": "#f4d6ff",
                        "hueShift": 0,
                        "saturationScale": 1,
                        "category": "Tokens",
                        "overlayText": "2",
                        "overlayBold": True,
                        "elementName": "image1515415",
                    },
                ],
            },
        ],
    }


def build_chat_payload(current_card_base64: str | None, face_base64: str | None) -> dict:
    """Build a /chat request payload matching ChatRequest."""
    return {
        "messages": [
            {"role": "user", "content": "Je veux que tu fasses des regles jeu de 7 familles ?"},
        ],
        "current_deck_metadata": json.dumps(build_deck_metadata()),
        "user_memory": json.dumps(
            {"user_context": "", "preferences": ["UNO game", "deck building games"]}
        ),
        "current_card_id": "0f9d41dd-daff-47f2-9fbc-8ab985b2feee",
        "message_run_button": "chat-message",
        "message_context": "card-creator",
        "current_card_base64": current_card_base64,
        "face_base64": face_base64,
        "image_generation_source": None,
        "max_history": 10,
        "template_config": json.dumps(
            {
                "template_name": "Candy2.png",
                "template_id": "c3824f24-9ce4-4d19-b6da-f6a8675b5b2c",
                "description": "fantasy",
                "recommended_tokens": [""],
                "description_zone_brightness": "light",
                "title_zone_brightness": "light",
                "family_zone_brightness": "light",
                "is_possible_to_add_custom_element_in_description_zone": True,
            }
        ),
        "ask_create_rules": False,
        "user_firstname": "John",
    }


def test_health(api_url, api_token):
    """Test the /warm-up endpoint."""
    headers = {"Authorization": f"Bearer {api_token}"}
    response = requests.get(f"{api_url}/warm-up", headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "warmed_up"


def test_chat_with_metadata(api_url, api_token):
    """Test the /chat endpoint with full deck metadata and a card image."""
    current_card_base64 = encode_image_to_base64(INPUT_IMAGE_FOLDER, "current_card_base64.png")

    payload = build_chat_payload(current_card_base64, face_base64=None)
    headers = {"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"}

    response = requests.post(f"{api_url}/chat", json=payload, headers=headers)
    assert response.status_code == 200, response.text

    result = response.json()
    assert isinstance(result["response"], str) and result["response"]
    assert "generate_image" in result
    assert "deck_metadata" in result
