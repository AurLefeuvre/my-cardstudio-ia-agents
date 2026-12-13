#!/usr/bin/env python3
"""Compile template configurations with custom elements positions and descriptions"""

import argparse
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

little_description_size_list = [
    "Cyberpunk 1",
    "Cyberpunk 2",
    "Cyberpunk 3",
    "Comics 2",
    "Disco",
    "Futurist 2",
    "Futurist 3",
    "Futurist 4",
    "Game 2",
    "Game 5",
    "Haunted 1",
    "Haunted 2",
    "Haunted 3",
    "Heros 5",
    "Simple 3",
    "Street Art 1",
]


def compile_template_info(
    template_configs_path: Path,
    custom_elements_positions_path: Path,
    template_description_path: Path,
    output_path: Path,
):
    """
    Compile template configurations with custom elements and descriptions.

    Args:
        template_configs_path: Path to template_configs.json
        custom_elements_positions_path: Path to custom_elements_positions.json
        template_description_path: Path to template_description.json
        output_path: Path where to save the compiled data
    """
    # Load input files
    with open(template_configs_path, encoding="utf-8") as f:
        template_configs = json.load(f)

    with open(custom_elements_positions_path, encoding="utf-8") as f:
        custom_elements_positions = json.load(f)

    with open(template_description_path, encoding="utf-8") as f:
        template_description = json.load(f)

    # Compile configurations
    compiled_configs = {}

    for template in template_configs.keys():
        # Skip safeTokenZones if present
        if template == "safeTokenZones":
            continue

        compiled_configs[template] = template_configs[template].copy()

        # Add description if available
        if template in template_description:
            compiled_configs[template]["description"] = template_description[template].get(
                "description", ""
            )
            compiled_configs[template]["recommended_tokens"] = template_description[template].get(
                "recommended_tokens", []
            )
            compiled_configs[template]["description_zone_brightness"] = template_description[
                template
            ].get("description_zone_brightness", "")
            compiled_configs[template]["title_zone_brightness"] = template_description[
                template
            ].get("title_zone_brightness", "")
            compiled_configs[template]["family_zone_brightness"] = template_description[
                template
            ].get("family_zone_brightness", "")
            if template in little_description_size_list:
                compiled_configs[template][
                    "is_possible_to_add_custom_element_in_description_zone"
                ] = "false"
            else:
                compiled_configs[template][
                    "is_possible_to_add_custom_element_in_description_zone"
                ] = template_description[template].get(
                    "is_possible_to_add_custom_element_in_description_zone", ""
                )

        # Add custom elements position if available
        if template in custom_elements_positions:
            compiled_configs[template]["custom_elements_position"] = custom_elements_positions[
                template
            ].get("custom_elements_position", [])

    # Save compiled output
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(compiled_configs, f, indent=2, ensure_ascii=False)

    logger.info(f"Compiled {len(compiled_configs)} templates → {output_path}")
    return compiled_configs


def main():
    parser = argparse.ArgumentParser(
        description="Compile template configurations with custom elements and descriptions"
    )
    parser.add_argument(
        "--template_configs", required=True, help="Path to template_configs.json file"
    )
    parser.add_argument(
        "--custom_elements_positions",
        required=True,
        help="Path to custom_elements_positions.json file",
    )
    parser.add_argument(
        "--template_description", required=True, help="Path to template_description.json file"
    )
    parser.add_argument(
        "--output",
        default=str(DATA_DIR / "compiled_template_configs.json"),
        help="Output JSON file path (default: compiled_template_configs.json)",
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

    # Validate input files
    template_configs_path = Path(args.template_configs)
    custom_elements_positions_path = Path(args.custom_elements_positions)
    template_description_path = Path(args.template_description)
    output_path = Path(args.output)

    missing_files = []
    for path in [template_configs_path, custom_elements_positions_path, template_description_path]:
        if not path.exists():
            missing_files.append(str(path))

    if missing_files:
        logger.error(f"Input file(s) not found: {', '.join(missing_files)}")
        return

    logger.info("Compiling template configurations...")
    compile_template_info(
        template_configs_path,
        custom_elements_positions_path,
        template_description_path,
        output_path,
    )
    logger.info("Done!")


if __name__ == "__main__":
    main()
