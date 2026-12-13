#!/usr/bin/env python3
"""Analyze template images with Gemini to generate template configuration JSON"""

import argparse
import base64
import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from pydantic import BaseModel

load_dotenv()
logger = logging.getLogger(__name__)


class TokenSuggestions(BaseModel):
    attack: list[str]
    defense: list[str]
    health: list[str]
    victory: list[str]
    resource: list[str]
    energy: list[str]
    family: list[str]
    action: list[str]
    recovery: list[str]


class LLMResponse(BaseModel):
    template_description: str
    token_suggestions: TokenSuggestions
    description_zone_brightness: str
    title_zone_brightness: str
    family_zone_brightness: str
    is_possible_to_add_custom_element_in_description_zone: str


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_elements_catalog() -> list[dict]:
    """Load the elements catalog from JSON"""
    catalog_path = DATA_DIR / "elements_description.json"

    with open(catalog_path, encoding="utf-8") as f:
        return json.load(f)


elements_catalog = load_elements_catalog()


def analyze_template_image(image_path: Path, client: genai.Client) -> dict:
    template_name = image_path.stem

    with Image.open(image_path) as img:
        img_width, img_height = img.size

    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    prompt = f"""Analyze this card game template and suggest matching game tokens.

    TASK 1: TEMPLATE DESCRIPTION
    Describe the template's visual style, design universe, and aesthetic in max 50 tokens.

    TASK 2: TOKEN MATCHING
    Based on the template's style from Task 1, analyze this catalog of available elements icons:
    {json.dumps(elements_catalog, indent=2)}

    For EACH category below, tokens from the catalog that best match the template's aesthetic:
    - Attack - max 2 elements icons
    - Defense - max 2 elements icons
    - Health - max 2 elements icons
    - Victory - max 2 elements icons
    - Resource - max 7 elements icons
    - Energy - max 2 elements icons
    - Family - max 2 elements icons
    - Action - include all 5 add_, 1 replay, 1 skip
    - Recovery - max 2 elements icons

    IMPORTANT RULES:
    - Only use "name" values from elements_catalog (e.g., "sword_01")
    - Choose elements icons that match the template's visual style and theme
    - Fill each category. Do not leave any category empty.


    TASK 3: TEMPLATE BRIGHTNESS
    description_zone_brightness (bottom zone of the card where you can write the description): light or dark
    title_zone_brightness (top zone of the card where you can write the title): light or dark
    family_zone_brightness (middle zone of the card where you can write the family): light or dark

    TASK 4: indicate if there is room to add a custom element in the descritpion zone (description-middle)
    is_possible_to_add_custom_element_in_description_zone: true or false
    if there are only the place for less than 80 caracters (4 lines) write false
    
    IMPORTANT RULES:
    OUTPUT FORMAT (strict JSON, no markdown):
    {{
        "template_description": "brief description of template style and universe",
        "description_zone_brightness": "light or dark",
        "title_zone_brightness": "light or dark",
        "family_zone_brightness": "light or dark",
        "is_possible_to_add_custom_element_in_description_zone": "true or false",
        "token_suggestions": {{
            "attack": ["element_1", "element_2"],
            "defense": ["element_1", "element_2"],
            "health": ["element_1", "element_2"],
            "victory": ["element_1", "element_2"],
            "resource": ["element_1", "element_2", "element_3", ..],
            "energy": ["element_1", "element_2"],
            "family": ["element_1", "element_2"],
            "action": ["element_1", "element_2", "element_3", "element_4", "element_5", "element_6", "element_7", "element_10"],
            "recovery": ["element_1", "element_2"]
        }}
    }}
    """

    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL_NAME", "gemini-3-pro-image-preview"),
            contents=[
                prompt,
                types.Part.from_bytes(data=base64.b64decode(image_data), mime_type="image/png"),
            ],
            config=types.GenerateContentConfig(
                # max_output_tokens=2500,
                temperature=0,
                response_mime_type="application/json",
                response_schema=LLMResponse,
            ),
        )

        analysis = LLMResponse.model_validate_json(response.text)

        print(analysis.model_dump_json(indent=2))

        return {
            "name": template_name.replace("_", " ").title(),
            "path": f"/card-resources/templates/{image_path.name}",
            "description": analysis.template_description,
            "recommended_tokens": analysis.token_suggestions.model_dump(),
            "description_zone_brightness": analysis.description_zone_brightness,
            "title_zone_brightness": analysis.title_zone_brightness,
            "family_zone_brightness": analysis.family_zone_brightness,
            "is_possible_to_add_custom_element_in_description_zone": analysis.is_possible_to_add_custom_element_in_description_zone,
        }
    except Exception as e:
        logger.error(f"Error analyzing template image: {e}")
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--templates_path", required=True)
    parser.add_argument("--output", default=str(DATA_DIR / "template_description.json"))
    parser.add_argument("--log_level", default="INFO")

    args = parser.parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level), format="%(levelname)s - %(message)s"
    )

    templates_path = Path(args.templates_path)
    if not templates_path.exists():
        logger.error(f"Path not found: {templates_path}")
        return

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    png_files = sorted(templates_path.glob("*.png"))
    logger.info(f"Found {len(png_files)} templates")

    results = {}
    for img_path in png_files:
        try:
            results[img_path.stem] = analyze_template_image(img_path, client)
            logger.info(f"✓ {img_path.stem}")
        except Exception as e:
            logger.error(f"✗ {img_path.stem}: {e}")
            continue

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    logger.info(f"Done: {len(results)}/{len(png_files)} → {args.output}")


if __name__ == "__main__":
    main()
