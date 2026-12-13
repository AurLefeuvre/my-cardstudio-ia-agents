#!/usr/bin/env python3
"""Analyze images with Gemini for card game design"""

import argparse
import base64
import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()
logger = logging.getLogger(__name__)


class LLMResponse(BaseModel):
    style: str = Field(description="Art style: fantasy, medieval, sci-fi, etc.")
    description: str = Field(max_length=500, description="How to use in game card")
    brightness: str = Field(description="brightness of the image: light or dark")
    need_overlay_text: bool = Field(
        description="true or false if the image needs an overlay text (e.g token cost need a value => true)"
    )
    possible_category_list: list[str] = Field(
        description="list categories where the image can be used"
    )


class ImageAnalysisResult(BaseModel):
    image_path: str
    category: str  # Tokens, Elements, etc.
    image_name: str
    style: str | None = None
    description: str | None = None
    brightness: str | None = None
    need_overlay_text: bool | None = None
    possible_category_list: list[str] | None = None


def analyze_elements_image(image_path: Path, client: genai.Client) -> ImageAnalysisResult:
    """Analyze single image with Gemini"""

    category = image_path.parent.name
    image_name = image_path.stem

    try:
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode()

        prompt = """Analyze this image for a card game. Provide:
        - style: Art style (fantasy, medieval, sci-fi, etc.)
        - description: How it could be used in a game card (max 50 tokens). Add "overlayText already set to [value]" if the image already has a value set.
        - brightness: brightness of the image (light or dark)
        - need_overlay_text: 
          true or false if the image needs an overlay text (e.g token cost need a value => true)
          If it is an object or is there is no place to write on the elements it is false
        - possible_category_list: list categories where the image can be used
            - Attack
            - Defense
            - Health
            - Victory
            - Resource
            - Energy
            - Family
            - Action (type include image like add cards, replay, skip, broke card, NO OTHER IMAGES)
            - Recovery

        **OUTPUT FORMAT:**
        Return ONLY this JSON format (no markdown, no code blocks):
        {
            "style": "Art style (fantasy, medieval, sci-fi, etc.)",
            "description": "How it could be used in a game card (max 50 tokens). Add 'overlayText already set to [value]' if the image already has a value set.",
            "brightness": "light or dark",
            "need_overlay_text": true or false,
            "possible_category_list": ["Attack", "Defense", "Health", "Victory", "Resource", "Energy", "Family", "Action", "Recovery"]
        }
        """

        image_part = types.Part.from_bytes(data=base64.b64decode(image_data), mime_type="image/png")

        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL_NAME", "no_model"),
            contents=[prompt, image_part],
            config=types.GenerateContentConfig(
                # max_output_tokens=600,
                temperature=0,
                response_mime_type="application/json",
                response_schema=LLMResponse,
            ),
        )
        llm_response = LLMResponse.model_validate_json(response.text)
        print(llm_response.model_dump_json(indent=2))
        return ImageAnalysisResult(
            image_path=f"/card-resources/elements/{category}/{image_name}.png",
            category=category,
            image_name=image_name,
            style=llm_response.style,
            description=llm_response.description,
            brightness=llm_response.brightness,
            need_overlay_text=llm_response.need_overlay_text,
            possible_category_list=llm_response.possible_category_list,
        )

    except Exception as e:
        logger.error(f"Failed to analyze {image_path}: {e}")
        raise e


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--element_path", required=True, help="Path to card-resources folder")
    parser.add_argument(
        "--log_level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"]
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level), format="%(levelname)s - %(message)s"
    )

    element_path = Path(args.element_path)
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    png_files = list(element_path.rglob("*.png"))
    logger.info(f"Found {len(png_files)} images")

    results = []
    for img_path in png_files:
        logger.info(f"Processing {img_path.relative_to(element_path)}")
        results.append(analyze_elements_image(img_path, client))

    output = Path(__file__).resolve().parent.parent / "data" / "elements_description.json"
    with open(output, "w", encoding="utf-8") as f:
        json.dump([r.model_dump() for r in results], f, indent=2, ensure_ascii=False)

    success = sum(1 for r in results)
    logger.info(f"Done: {success}/{len(results)} successful → {output}")


if __name__ == "__main__":
    main()
