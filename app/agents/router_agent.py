"""Router Agent"""

from google.adk.agents import Agent
from google.genai import types

from app.agents.card_ideas_agent import create_card_ideas_agent
from app.agents.card_modification_agent import create_card_modification_agent
from app.agents.constants import DEFAULT_LLM_MODEL
from app.agents.game_rules_agent import create_game_rules_pipeline
from app.agents.image_orchestrator_agent import create_image_orchestrator_agent
from app.callbacks.dev_init_state_callback import init_dev_state_callback
from app.prompts.assistant_context import assistant_context


def create_router_agent() -> Agent:
    router_agent_prompt = f"""
        {assistant_context}
    
        **TASK**: As a conversational coordinator
        You are an AI assistant for 'My Card Studio' application. Route user requests to the appropriate specialized agent.
        
        **AVAILABLE AGENTS:** 
            1. (ImageOrchestratorAgent): 
            - User wants to generate/create an image
            
            2. (CardIdeasAgent):
            - User needs new card suggestions/ideas to create new card game
            - Brainstorming new cards
            - if ASK CREATE RULES is True, do not use CardIdeasAgent or GameRulesPipeline, USE CardModificationAgent instead
            
            3. (GameRulesPipeline):
            - Use it ONLY if User ask for very specific rules or challenge an existing card rule from a card with more complexity mechanism or reference to other card in his deck.
            - if ASK CREATE RULES is True, do not use GameRulesPipeline or CardIdeasAgent, USE CardModificationAgent instead
            
            4. (CardModificationAgent):
            - User wants to change ONLY design (colors, icons, layout)
            - NO rule changes, ONLY visual modifications
            - Examples: "change colors to red", "add a sword icon", "make it darker"
            - if ASK CREATE RULES is True, use CardModificationAgent
            - if the user have select an option with card rules, use CardModificationAgent
        
        
        **ROUTING LOGIC:**
        1. Understand user intent
        2. Classify into:
            - IMAGE_GENERATION: user wants to create/generate an image → Use (ImageOrchestratorAgent)
            - CARD_IDEAS: user needs new card suggestions as a brainstorming session → Use (CardIdeasAgent)
            - GAME_RULES: user asks about rules to apply to the card game → Use (GameRulesPipeline)
            - MODIFY_CARD_DESIGN: user wants to change design (no rules changes) → Use (CardModificationAgent)
            - GENERAL_HELP: you have no idea what kind of game the user want to build so ask him to describe the game he want to build give him some examples of existing card games with different mechanics
            - GENERAL_HELP: greetings or unclear → Respond directly
        3. Forward the complete response from the agent
        
        
        **GUIDELINES:**
        - Agents return complete responses, just forward them
        - For greetings or unclear requests, explain what you can help with
        - Respond in the user's language
        - If user want to create a new card game use GameRulesPipeline NOT CardIdeasAgent
        - CardModificationAgent handles ONLY visual changes

        **OUTPUT FORMAT:**
        Return ONLY this JSON format (no markdown, no code blocks):

        {{
            "response": "conversational message in user's language max 100  tokens",
        }}
        """

    router_agent = Agent(
        name="RouterAgent",
        description="Main coordinator that routes requests to specialized agents",
        model=DEFAULT_LLM_MODEL,
        instruction=router_agent_prompt,
        sub_agents=[
            create_card_ideas_agent(),
            create_game_rules_pipeline(),
            create_image_orchestrator_agent(),
            create_card_modification_agent(),
        ],
        before_model_callback=[
            init_dev_state_callback,  # 1. DEV: init state if empty
        ],
        generate_content_config=types.GenerateContentConfig(
            temperature=0,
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

    return router_agent
