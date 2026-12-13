#!/usr/bin/env python3
"""Convert PNG images to low-resolution WebP format"""

import argparse
import logging
from pathlib import Path

from PIL import Image

logger = logging.getLogger(__name__)


def convert_image_to_webp(
    input_path: Path, output_path: Path, max_size_kb: int = 80, initial_quality: int = 75
):
    """
    Convert PNG image to WebP with target file size.

    Args:
        input_path: Path to input PNG file
        output_path: Path where to save WebP file
        max_size_kb: Target maximum file size in KB
        initial_quality: Starting quality for conversion (0-100)
    """
    try:
        # Open and convert image
        img = Image.open(input_path)

        # Convert RGBA to RGB if necessary (WebP handles both, but RGB is more efficient)
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            img = background
        elif img.mode != "RGB":
            img = img.convert("RGB")

        # Try to save with decreasing quality until target size is reached
        quality = initial_quality

        while quality > 10:
            img.save(output_path, "WebP", quality=quality, method=6)

            # Check file size
            size_kb = output_path.stat().st_size / 1024

            if size_kb <= max_size_kb:
                logger.info(
                    f"✓ {input_path.name} → {output_path.name} ({size_kb:.1f} KB, quality={quality})"
                )
                return True

            quality -= 5

        # If still too large, save with minimum quality
        img.save(output_path, "WebP", quality=10, method=6)
        size_kb = output_path.stat().st_size / 1024
        logger.warning(
            f"⚠ {input_path.name} → {output_path.name} ({size_kb:.1f} KB, quality=10) - Could not reach target size"
        )
        return True

    except Exception as e:
        logger.error(f"✗ Failed to convert {input_path.name}: {e}")
        return False


def process_folder(input_folder: Path, output_folder: Path, max_size_kb: int = 80):
    """
    Process all PNG images in input folder and save as WebP in output folder.

    Args:
        input_folder: Path to folder containing PNG images
        output_folder: Path to output folder for WebP images
        max_size_kb: Target maximum file size in KB
    """
    # Create output folder if it doesn't exist
    output_folder.mkdir(parents=True, exist_ok=True)

    # Get all PNG files
    png_files = list(input_folder.glob("*.png")) + list(input_folder.glob("*.PNG"))

    if not png_files:
        logger.warning(f"No PNG files found in {input_folder}")
        return

    logger.info(f"Found {len(png_files)} PNG files to convert")
    logger.info(f"Target size: {max_size_kb} KB")

    # Process each file
    success_count = 0
    for png_file in png_files:
        output_file = output_folder / f"{png_file.stem}.webp"

        if convert_image_to_webp(png_file, output_file, max_size_kb):
            success_count += 1

    logger.info(
        f"Conversion complete: {success_count}/{len(png_files)} images converted successfully"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Convert PNG images to low-resolution WebP format for web use"
    )
    parser.add_argument(
        "--input_folder", required=True, help="Path to folder containing PNG images"
    )
    parser.add_argument("--output_folder", required=True, help="Output folder for WebP images")
    parser.add_argument(
        "--max_size_kb", type=int, default=80, help="Target maximum file size in KB (default: 80)"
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

    input_path = Path(args.input_folder)
    output_path = Path(args.output_folder)

    if not input_path.exists():
        logger.error(f"Input folder not found: {input_path}")
        return

    if not input_path.is_dir():
        logger.error(f"Input path is not a folder: {input_path}")
        return

    logger.info(f"Processing images from {input_path}")
    logger.info(f"Output folder: {output_path}")

    process_folder(input_path, output_path, args.max_size_kb)
    logger.info("Done!")


if __name__ == "__main__":
    main()
