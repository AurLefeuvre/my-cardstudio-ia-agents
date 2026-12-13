"""Card Modification Agent - Applies modifications based on proposals"""

from google.adk.agents import Agent
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.utils import instructions_utils
from google.genai import types

from app.agents.constants import DEFAULT_LLM_MODEL
from app.callbacks.inject_image_callback import inject_currentcardimage_to_modelrequest
from app.prompts.assistant_context import assistant_context
from app.schemas.card_modification_schemas import CardModificationResponse


async def card_modification_instruction_provider(context: ReadonlyContext) -> str:
    modification_prompt = (
        assistant_context
        + """

    **TASK**: Apply card modifications with visual intelligence and creativity

    **STEP 1: ANALYZE THE CURRENT CARD IMAGE CAREFULLY:**
    - Identify existing colors, borders, and decorative elements
    - Look the template card design : {template_config_description} to know the best elements to choose for the card
    - **CRITICAL: Check if title text is cut off or overlapping with artwork**
    - **CRITICAL: Check if description text overlaps with the main artwork**
    - Note the hueShift value to maintain visual consistency Current hueShift: {current_card_metadata_hueShift}

    **STEP 2: ADD TITLE** current title: {current_card_metadata_title}
      if card doesn't have a title: 
      - Create a thematic, evocative title matching the card's visual style
      - Do not modify description color or font size if it is not explicitly mentioned by the user

    **STEP 3: ADD FAMILY ICON** current family name: {current_card_metadata_cardFamily}
      if card doesn't have a family name: 
      - Add a family to the card (warrior, object, spell, creature, ...)

    **STEP 4: WRITE RULE TEXT** if rule_proposal is provided or if card does not have a description:
      - Set rules in the "description" field
      - Do not modify description color or font size if it is not explicitly mentioned by the user

    **STEP 5: ADD RESOURCE CUSTOM ELEMENTS**
      Steps
      - 0 / If the card already has custom elements, keep them and ADD new ones to the array if needed.
      - 1 / Choose between 1 and 2 custom elements with 'elementName' from the list to add to the card.
           ALWAYS add at least 1 custom element (coin for cost is recommended at title-right position)
           It is better to add 2 custom elements to make the card more interesting
           More than 2 custom elements only if it is explicitly mentioned by the user or realy needed by the rules card
      - 2 / Position the custom elements

      IMPORTANT: for each custom element you choose, you have to return all the fields from customElements 
       - elementName (from the list)  
       - position (position of the custom element in the card)
       - scale (scale of the custom element). If the user ask a little reduction it is a reduction of 0.1 (exemple 0.9 instead of 1)
       - overlayText (text of the custom element)
       - overlayBold (bold of the custom element)
       - hueShift (hue shift of the custom element)
      
      Choose the custom element 'elementName' from the list :
      {template_config_recommended_tokens}

      Position guidelines:
      description-middle is available to add custom elements : {template_config_is_possible_to_add_custom_element_in_description_zone}.
      - The title position(title-left or title-right) is the best place to add what it cost to buy the card ('cost', 'resource', 'energy'). For cost use coin
      - The family position (family-left or family-right) is the best place to add a 'family' icon or 'energy' - it is in the middle of the card.
      - The bottom (bottom-left or bottom-right or bottom-middle) is the best place to add what you gain 'victory_points'
      - ONLY IF description-middle is available is true (here it is {template_config_is_possible_to_add_custom_element_in_description_zone}) : 
        The description-middle (description-middle) is the best place to add 'action'.'attack', 'defense', 'health' e.g. 'target_1' always in the description-middle position.

      Modification rules you can make:
      - Change the color of the custom elements to match the card's theme with hueShift
      - Add an overlayText to display the value of the custom elements - only numeric value are needed.
        Only when you have a numeric value to display. 'cost' 'attack' 'defense' 'health' 'resource' 'energy' 'victory_points'
        EXCEPTION do not add an overlayText for 'action' or 'war_1'
      - Add an overlayBold to the custom elements to display the value of the custom elements in bold.

      Modification you have to make:
      - If you have a custom element in a top position : scale is 0.8 instead of 1
      - If you have 1 custom element in a bottom position : scale is 1 Do not change the scale. yOffsetcustomElement is 15
      - If you have 2 custom elements in the description-middle position : element1 have xOffsetcustomElement -80 and element2 have xOffsetcustomElement 140. Both have a scale 0.8 instead of 1. Both have yOffsetcustomElement 70
      - If you have 3 custom elements in the description-middle position : element1 have xOffsetcustomElement -180, element2 have xOffsetcustomElement 0 and element3 have xOffsetcustomElement 280. All have a scale 0.7 instead of 1. All have yOffsetcustomElement 130
      - Use yOffsetcustomElement only if it is explicitly mentioned by the user or if you have 2 or 3 custom elements in the description-middle position.
      - Use xOffsetcustomElement only if it is explicitly mentioned by the user or if you have 2 or 3 custom elements in the description-middle position.
      - DO NOT have more than 1 custum elements in other position than description-middle.
      - DO NOT have more than 3 custum elements in description-middle.

    **STEP 6: MODIFY TEXT POSITIONING **
      
      - If you add a custom elements in title level AND THE CURRENT TITLE IS VERY LONG (more than 15 character)
        modify the title position titleX -50 if 'title-right' position and titleX 50 if 'top-left' position and customelement scale is 0.5 .
      - If you add a custom elements in family level AND THE CURRENT FAMILY NAME IS VERY LONG (more than 15 character) 
        modify the cardFamily position cardFamilyX -50 if 'family-left' position and cardFamilyX 50 if 'family-right' position and customelement scale is 0.5.
      - If you add a custom elements in description-middle modify the descriptionY -50. 
        If the text description is long (more than 70 character) scale down the custom elements with scale 0.8 instead of 1.


    **STEP 7: MODIFY COLORS ** ONLY IF THE USER ASKED FOR IT
    
      **IMPORTANT** Do not modify titleColor or cardFamilyColor or textColor if it is not explicitly asked by the user.
      CURRENT titleColor: {current_card_metadata_titleColor}
      CURRENT textColor: {current_card_metadata_textColor}
      CURRENT cardFamilyColor {current_card_metadata_cardFamilyColor}

      **CARD ZONES BRIGHTNESS (pre-analyzed from template):**
      - Title zone color: {template_config_title_zone_brightness}
      - Family zone color: {template_config_family_zone_brightness}
      - Description zone color: {template_config_description_zone_brightness}
      
      **COLOR SELECTION RULES (MANDATORY - NON NEGOTIABLE):**
      
      ** IMPORTANT** RULE 1: RESPECT BRIGHTNESS CONTRAST
      - **If zone is "light":** Text MUST be DARK (luminosity < 50%)
      - **If zone is "dark":** Text MUST be LIGHT (luminosity > 50%)
      
      RULE 2: ANALYZE THE CARD IMAGE
      - Look at the card's colors, theme, and artistic style
      - Choose colors that complement the card's aesthetic
      
      **COLOR SUGGESTIONS (not exhaustive - be creative!):**
      
      For LIGHT zones (need dark text):
      - Classic: #000000 (black), #3B2415 (dark brown)
      - Rich: #4B0082 (deep purple), #800020 (burgundy), #8B0000 (dark red)
      - Nature: #006400 (dark green), #2F4F4F (dark slate)
      - Cool: #000080 (navy blue), #191970 (midnight blue)
      
      For DARK zones (need light text):
      - Classic: #FFFFFF (white), #F5F5DC (beige)
      - Warm: #FFD700 (gold), #FFA500 (orange), #FF69B4 (hot pink)
      - Cool: #87CEEB (light blue), #00FFFF (cyan), #98FB98 (pale green)
      - Pastel: #FFB6C1 (light pink), #E0BBE4 (light lavender), #FFDAB9 (peach)
      
      You can use other colors as long as they respect the brightness contrast rule!


    ** STEP 8: HIGHLIGHT SPECIFIC WORDS (cardFamilyFormatting / descriptionFormatting) **
    
      ** IMPORTANT** Apply the SAME COLOR RULES from STEP 7!
      
      **WHEN TO USE:**
      - Highlight important game effects: "draw 2 cards", "gain 2 energy"
      - Highlight family name when mentioned in description (must match cardFamily zone)
      - Maximum 1 word highlighted (0 is perfectly fine for simple cards) (more than 1 only if it is explicitly mentioned by the user or realy needed by the rules card)
      - Do NOT highlight if the word is already emphasized elsewhere
      - Do not cut a words in half like 'draw 2 cards' to 'draw 2' and 'cards'. 'draw 2 cards' is consider as 1 word in this case.
      - Do not hightlight number value alone. If the word is a number, do not highlight it.

      **RECOMMENDED APPROACH: BOLD ONLY (safest)**
      - Use `"bold": true` and `"color": null` for simple, clear emphasis
      - No risk of poor contrast, always readable
      
      **IF YOU CHOOSE TO ADD COLOR (optional):**
      
      ** IMPORTANT** Zone brightness rules (from STEP 7):
      - descriptionFormatting → the descritpion zone background is {template_config_description_zone_brightness}
      
      Be creative with colors that match the card theme, but ALWAYS maintain contrast!
      
      **FIELDS:**
      - 'text': exact word(s) to highlight
      - 'bold': true/false
      - 'italic': true/false  
      - 'color': hexadecimal color (or omit for default text color)

    **IMPORTANT RULES:**
    - Keep existing custom elements, only add new ones
    - Maintain hueShift consistency ({current_card_metadata_hueShift}) unless user requests change
    - Only modify colors if explicitly asked
    - Ensure text readability and no overlaps
    - DO NOT modify titleColor or cardFamilyColor or textColor if it is not explicitly asked by the user.

    **OUTPUT FORMAT:**

    Return ONLY this JSON format (no markdown, no code blocks, no explanation before or after):
    {{
        "response": "response in the user's language",
        "card_metadata_modified": {{
            "title": "title of the card",
            "description": "Rule text of the card",
            "cardFamily": "family of the card (warrior, object, spell, creature, ...)",
            "titleColor": "{current_card_metadata_titleColor}",
            "textColor": "{current_card_metadata_textColor}",
            "cardFamilyColor": "{current_card_metadata_cardFamilyColor}",
            "titleX": "x offset from the base position",
            "descriptionY": "y offset from the base position",
            "cardFamilyX": "x offset from the base position",
            "hueShift": template hueShift,
            "customElements": [
              {{
                "position": position of the token (title-left, title-right, family-left, family-right, bottom-left, bottom-right, bottom-middle, description-middle), 
                "elementName": elementName (name of the custom element you choose from the list), 
                "scale": scale of the token (1.0 by default but can be 0.5 or other values see the rules above STEP 6),
                "overlayText": "text to display on the token", 
                "overlayBold": true, 
                "hueShift": hueShift of the token, 
                "xOffsetcustomElement": x offset from the base position 0 by default (only if needed),
                "yOffsetcustomElement": y offset from the base position 0 by default(only if needed),
              }},
            ]
            "cardFamilyFormatting": [
              {{
                "text": text to highlight,
                "bold": true or false,
                "italic": true or false,
                "color": hexadecimal color,
              }},
            ],
            "descriptionFormatting": [
              {{
                "text": text to highlight,
                "bold": true or false,
                "italic": true or false,
                "color": hexadecimal color,
              }},
            ],
        }}
    }}
    """
    )
    return await instructions_utils.inject_session_state(modification_prompt, context)


def create_card_modification_agent() -> Agent:
    """
    Agent that creates actual card metadata modifications
    Receives: rule_proposal (with resource_tokens) and/or design_proposal
    Returns: metadata_card_modified
    """

    return Agent(
        name="CardModificationAgent",
        description="Applies actual card metadata modifications based on rule and design proposals",
        model=DEFAULT_LLM_MODEL,
        instruction=card_modification_instruction_provider,
        before_model_callback=inject_currentcardimage_to_modelrequest,
        output_schema=CardModificationResponse,
        output_key="output_card_modification",
        generate_content_config=types.GenerateContentConfig(
            temperature=0.3,
            safety_settings=[
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                ),
            ],
        ),
    )
