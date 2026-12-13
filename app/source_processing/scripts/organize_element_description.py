#!/usr/bin/env python3
"""Convert list of card elements to dictionary with custom key"""

import argparse
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def process_elements_to_dict(input_json_path: Path, output_json_path: Path, key_field: str):
    """
    Convert list of elements to dictionary using specified key field.

    Args:
        input_json_path: Path to input JSON file (list format)
        output_json_path: Path where to save the processed data
        key_field: Field name to use as dictionary key (e.g., 'image_name', 'src', 'category')
    """
    # Load input data
    with open(input_json_path, encoding="utf-8") as f:
        elements_list = json.load(f)

    # Convert list to dictionary
    elements_dict = {}

    for element in elements_list:
        # Get the key value
        key_value = element.get(key_field)

        if key_value is None:
            logger.warning(f"Element missing key field '{key_field}': {element}")
            continue

        # Create a copy without the key field
        element_data = {k: v for k, v in element.items() if k != key_field}

        # Add to dictionary
        if key_value in elements_dict:
            logger.warning(f"Duplicate key '{key_value}' found, overwriting previous entry")

        elements_dict[key_value] = element_data

    # Save output
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(elements_dict, f, indent=2, ensure_ascii=False)

    logger.info(f"Processed {len(elements_dict)} elements → {output_json_path}")
    logger.info(f"Used '{key_field}' as dictionary key")
    return elements_dict


def main():
    parser = argparse.ArgumentParser(
        description="Convert list of card elements to dictionary with custom key"
    )
    parser.add_argument("--input_json", required=True, help="Path to input JSON file (list format)")
    parser.add_argument("--output_json", required=True, help="Output JSON file path")
    parser.add_argument(
        "--key_field",
        default="image_name",
        help="Field name to use as dictionary key (default: image_name)",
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
    process_elements_to_dict(input_path, output_path, args.key_field)
    logger.info("Done!")


if __name__ == "__main__":
    main()
