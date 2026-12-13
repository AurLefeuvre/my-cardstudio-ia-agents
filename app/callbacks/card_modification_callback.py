"""
Card modification utilities.
The function process_card_modification is called in the main.py file and not in the agent as a callback.
"""

import json
import uuid
from pathlib import Path
from typing import Any

from app.utils import get_card_metadata


def load_elements_description_by_name() -> dict[str, Any]:
    """Load the elements description"""
    current_file = Path(__file__).resolve()
    app_dir = current_file.parent.parent
    json_path = app_dir / "source_processing" / "data" / "elements_description_by_name.json"

    with open(json_path, encoding="utf-8") as f:
        return json.load(f)


def process_text_formatting(formatting_list: list, source_text: str, FormattingClass) -> list:
    """
    Process text formatting entries, expanding multi-word texts into individual word entries.

    Args:
        formatting_list: List of formatting entries to process
        source_text: The full text to find word indices in (e.g., cardFamily or description)
        FormattingClass: The output class to use (CardFamilyFormattingOutputAPI or DescriptionFormattingOutputAPI)

    Returns:
        List of formatting entries with wordIndex set for each word
    """
    source_words = source_text.split()
    expanded_formatting = []

    for formatting_entry in formatting_list:
        try:
            formatting_words = formatting_entry.text.split()

            for word in formatting_words:
                try:
                    # Find the index of this word in source_words
                    word_index = source_words.index(word)

                    # Create a new formatting entry for this word
                    expanded_formatting.append(
                        FormattingClass(
                            text=word,
                            bold=formatting_entry.bold,
                            italic=formatting_entry.italic,
                            color=formatting_entry.color,
                            wordIndex=word_index,
                        )
                    )
                except ValueError:
                    print(f"⚠️ Word '{word}' not found in text '{source_text}'")
                    continue

        except Exception as e:
            print(f"❌ Error processing text formatting '{formatting_entry.text}': {e}")
            continue

    return expanded_formatting


def process_custom_elements(
    custom_elements: list, template_config: dict[str, Any], elements_description: dict[str, Any]
):
    """
    Process custom elements by adding position and metadata.

    Args:
        custom_elements: List of custom elements to process
        template_config: Template configuration with positions
        elements_description: Elements metadata
    """
    for custom_element in custom_elements:
        try:
            if not elements_description[custom_element.elementName]["need_overlay_text"]:
                custom_element.overlayText = None
            else:
                custom_element.overlayText = custom_element.overlayText
            if elements_description[custom_element.elementName]["brightness"] == "light":
                custom_element.overlayColor = "#000000"
            else:
                custom_element.overlayColor = "#FFFFFF"
            # Get the position of the custom element from position key in template_config
            position = custom_element.position
            custom_element.x = (
                template_config["custom_elements_position"][position]["x"]
                + custom_element.xOffsetcustomElement
            )
            custom_element.y = (
                template_config["custom_elements_position"][position]["y"]
                + custom_element.yOffsetcustomElement
            )

            # Add the custom element metadata not returned by the agent
            custom_element.category = elements_description[custom_element.elementName]["category"]
            custom_element.src = elements_description[custom_element.elementName]["image_path"]
            custom_element.id = str(uuid.uuid4())
            custom_element.opacity = 1
            custom_element.type = "image"
            custom_element.hueShift = 0
            custom_element.overlaySize = 90
            custom_element.saturationScale = 1
        except Exception as e:
            print(f"❌ Error adding custom element {custom_element.elementName}: {e}")
            continue


def process_card_modification(
    output_card_modification: dict[str, Any],
    deck_metadata: dict[str, Any],
    card_id: str,
    template_config: dict[str, Any],
) -> dict[str, Any] | None:
    """Apply modifications to card and return updated card."""

    from app.schemas.card_modification_schemas import (
        CardFamilyFormattingOutputAPI,
        CardModificationOutputAPI,
        DescriptionFormattingOutputAPI,
    )

    modification = CardModificationOutputAPI(**output_card_modification)

    if not modification.card_metadata_modified:
        return None

    # Get card metadata first
    card = get_card_metadata(deck_metadata, card_id)
    if not card:
        print(f"❌ Card {card_id} not found")
        return None

    # Load elements description
    elements_description = load_elements_description_by_name()

    # Process card family formatting
    if modification.card_metadata_modified.cardFamilyFormatting:
        card_family_text = (
            modification.card_metadata_modified.cardFamily
            if modification.card_metadata_modified.cardFamily
            else card["cardFamily"]
        )
        modification.card_metadata_modified.cardFamilyFormatting = process_text_formatting(
            modification.card_metadata_modified.cardFamilyFormatting,
            card_family_text,
            CardFamilyFormattingOutputAPI,
        )

    # Process description formatting
    if modification.card_metadata_modified.descriptionFormatting:
        description_text = (
            modification.card_metadata_modified.description
            if modification.card_metadata_modified.description
            else card["description"]
        )
        modification.card_metadata_modified.descriptionFormatting = process_text_formatting(
            modification.card_metadata_modified.descriptionFormatting,
            description_text,
            DescriptionFormattingOutputAPI,
        )

    # Process custom elements
    if modification.card_metadata_modified.customElements:
        process_custom_elements(
            modification.card_metadata_modified.customElements,
            template_config,
            elements_description,
        )

    # Apply modifications to card
    card.update(modification.card_metadata_modified.model_dump(exclude_none=True))
    print(f"✅ Card {card_id} updated")

    return card
