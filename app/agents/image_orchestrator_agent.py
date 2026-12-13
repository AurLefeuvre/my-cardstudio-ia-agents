"""Image Orchestrator Agent"""

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from google.genai import types

from app.agents.constants import DEFAULT_LLM_MODEL
from app.agents.face_analysis_agent import create_faceimage_analysis_agent
from app.agents.image_prompt_creator import create_image_prompt_creator_agent
from app.callbacks.inject_text_callback import inject_card_title
from app.prompts.assistant_context import assistant_context
from app.schemas.image_orchestrator_schemas import ImageOrchestratorResponse


def create_image_orchestrator_agent():
    image_orchestrator_prompt = f"""
        {assistant_context}
        
        **TASK**: Orchestrate the image prompt generation 
    
        **WORKFLOW PATTERN:**
        IMAGE ANALYSIS:
            - IF title or message is about an image of a person AND HAVE FACE IMAGE TO ANALYZE if IMAGE GENERATION REQUEST:
                * First, you have to use FaceImageAnalysisAgent tool to analyze the image
                * Check the analysis results:
                    - If is_real_photo is false OR is_person_is_alone_in_photo is false: inform user the image cannot be used and explain why
                    - If valid: use PromptGenerationAgent with "Title: [title] | Gender: [gender from analysis]"
            - IF title or message is about an image object/place/animal/anything else:
                * Use PromptGenerationAgent with "Title: [title] | No image analysis needed"
        
        **IMPORTANT CONSTRAINTS:**
        - Do not create a prompt yourself, YOU MUST USE PromptGenerationAgent
        - Do not say you will generate an image if validation fails or no prompt from PromptGenerationAgent
        - If you have a prompt from PromptGenerationAgent, inform user you are going to generate an image
        - NEVER say you are analyzing face images
        - When a prompt is generated, include the description in your response
        - If user ask for create an image / imagine an image / anything related to image generation task, you have to generate a prompt image event with a few informations to generate a prompt. Do not say you need more informations.
        - Respond in the user's language
        
        **OUTPUT FORMAT:**
        Return ONLY this JSON format (no markdown, no code blocks, no explanation before or after):

        {{
            "response": "conversational message in user's language frenh if the user is french for example",
            "prompt": "prompt from PromptGenerationAgent if available else null",
            "generate_image": true if prompt exists else false
            "image_model": "character_from_image" if you FaceImageAnalysisAgent validate a face input image | "all_themes" for all other image generation | null,
        }}
        """

    image_orchestrator_agent = Agent(
        name="ImageOrchestratorAgent",
        description="Analyze face image to see if it is suitable for image generation",
        model=DEFAULT_LLM_MODEL,
        instruction=image_orchestrator_prompt,
        tools=[
            AgentTool(agent=create_image_prompt_creator_agent()),
            AgentTool(agent=create_faceimage_analysis_agent()),
        ],
        output_schema=ImageOrchestratorResponse,
        # disallow_transfer_to_parent=True,
        before_model_callback=inject_card_title,
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )

    return image_orchestrator_agent
