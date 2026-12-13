"""Tool for querying custom elements catalog"""

import json
import os

from google.adk.tools import FunctionTool


def load_elements_catalog() -> list[dict]:
    """Load the elements catalog from JSON"""
    catalog_path = os.path.join("app", "source_processing", "data", "elements_description.json")

    with open(catalog_path, encoding="utf-8") as f:
        return json.load(f)


def query_custom_elements(category: str) -> list[dict]:
    """
    Query the catalog of custom visual elements by category.
    Returns ALL elements in the specified category.

    **Categories:**
    - **Objects**: weapons, tools, buildings (swords, bows, helmets, pickaxes, etc.)
    - **Resources**: materials and energy (gold, wood, potions, mana, flames, etc.)
    - **Tokens**: indicators and symbols (coins, shields, skip, replay, etc.)

    **Usage examples:**
    - Attack rules → query(category="Objects") then pick sword/weapon
    - Defense → query(category="Tokens") then pick shield
    - Draw/pioche → query(category="Tokens") then pick add/plus icons
    - Resources → query(category="Resources") then pick gold/wood/mana

    Returns complete list of elements with image_path, category, image_name, style, description.
    The LLM should then select the most appropriate element from the results.

    Args:
        category: Category to filter ('Objects', 'Resources', 'Tokens', or 'All')

    Returns:
        List of ALL elements in that category with:
        - image_path
        - category
        - image_name
        - style
        - description
    """
    elements = load_elements_catalog()

    # Filter by category
    if category.lower() != "all":
        elements = [e for e in elements if e["category"].lower() == category.lower()]

    return elements


query_custom_elements_tool = FunctionTool(func=query_custom_elements)
