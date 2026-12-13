#!/usr/bin/env python3
"""Process custom elements positions from metadata JSON file"""

import argparse
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def process_custom_elements(input_json_path: Path, output_json_path: Path):
    """
    Process custom elements from metadata JSON and map their positions.

    Args:
        input_json_path: Path to custome_elements_reference.json
        output_json_path: Path where to save the processed data
    """
    # Load metadata
    with open(input_json_path, encoding="utf-8") as f:
        metadata = json.load(f)

    # Element position mapping
    element_mapping = {
        0: {"position": "title-left"},
        1: {"position": "title-right"},
        2: {"position": "family-left"},
        3: {"position": "family-right"},
        4: {"position": "bottom-left"},
        5: {"position": "bottom-right"},
        6: {"position": "bottom-middle"},
        7: {"position": "description-middle"},
    }

    custom_elements_position_all_cards = {}

    for card in metadata.get("cards", []):
        custom_elements_position = {}
        y_title_left = None

        for element_index, element in enumerate(card.get("customElements", [])):
            position = element_mapping[element_index].get("position")

            # Store y_title_left for alignment
            if "-left" in position:
                y_title_left = element.get("y")

            custom_elements_position[position] = {
                "x": element.get("x"),
                "y": y_title_left
                if "-right" in position and y_title_left is not None
                else element.get("y"),
                "scale": element.get("scale"),
            }

        card_name = card.get("templateCard").replace(".png", "")
        custom_elements_position_all_cards[card_name] = {
            "custom_elements_position": custom_elements_position,
        }

    # Save output
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(custom_elements_position_all_cards, f, indent=2, ensure_ascii=False)

    logger.info(f"Processed {len(custom_elements_position_all_cards)} cards → {output_json_path}")
    return custom_elements_position_all_cards


def main():
    parser = argparse.ArgumentParser(
        description="Process custom elements positions from metadata JSON"
    )
    parser.add_argument(
        "--input_json", required=True, help="Path to custome_elements_reference.json file"
    )
    parser.add_argument(
        "--output_json",
        default=str(DATA_DIR / "custom_elements_positions.json"),
        help="Output JSON file path (default: custom_elements_positions.json)",
    )
    parser.add_argument(
        "--log_level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level), format="%(levelname)s - %(message)s"
    )

    input_path = Path(args.input_json)
    output_path = Path(args.output_json)

    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        return

    logger.info(f"Processing {input_path}")
    process_custom_elements(input_path, output_path)
    logger.info("Done!")


if __name__ == "__main__":
    main()
