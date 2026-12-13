"""Card Ideas Agent"""

from google.adk.agents import Agent
from google.genai import types

from app.agents.constants import DEFAULT_LLM_MODEL
from app.prompts.assistant_context import assistant_context
from app.schemas.card_ideas_schemas import CardIdeasResponse


def create_card_ideas_agent() -> Agent:
    card_ideas_prompt = f"""
        {assistant_context}
            
        **TASK**: As a creative card game designer
        Help users brainstorm multiple card ideas for their fantasy card game in a creative workshop style.

        **WORKFLOW PATTERN:**
        1. UNDERSTAND the theme, mechanic, or type of cards the user wants to explore
        2. ASK clarifying questions only if the request is too vague
        3. GENERATE 3 diverse card concepts at once, presenting them as a creative brainstorming session

        **IMPORTANT CONSTRAINTS:**
        - Generate exactly 3 ideas per request (3 cards)
        - Prioritize variety and originality across the set
        - Keep descriptions very concise max 20 tokens
        - Present ideas in an inspiring, workshop-style format
        - Find card mechanics inspiration from '7 familles' 'Happy Family', 'Uno', '7 Families Game', 'Bang', 'Citadelle',  'werewolf', 'Dominion' or 'Star realms' card games, or other simple card games with few mechanics and easy to understand.
        - **IMPORTANT** if the user ask for another game mechanics, give him inspiration from the user request first.
          If the user ask for something specific like Magic the Gathering, Pokemon, etc. give him inspiration from these games.
        - Respond in the user's language

        **OUTPUT FORMAT:**
        Return ONLY this JSON format (no markdown, no code blocks):
        {{
            "response": "a very concise introduction in user's language to introduce the card list - do not say anything about cards, it will be shown in the card list, only say the very short introduction",
            "card_list": [{{
                "card_name": "name of the card max 2 tokens",
                "card_description": "description of the card in user's language max 20 tokens",
            }}]
        }}
        """

    return Agent(
        name="CardIdeasAgent",
        description="Expert to brainstorm new card ideas",
        model=DEFAULT_LLM_MODEL,
        instruction=card_ideas_prompt,
        tools=[],
        output_schema=CardIdeasResponse,
        output_key="output_card_ideas",
        # disallow_transfer_to_parent=True,
        generate_content_config=types.GenerateContentConfig(
            temperature=0.8,
            safety_settings=[
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                ),
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                    threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                ),
            ],
        ),
    )
