"""Schemas for the Image Orchestrator Agent"""

from typing import Optional

from pydantic import BaseModel, Field


class ImageOrchestratorResponse(BaseModel):
    """Response for the Image Orchestrator Agent"""

    response: str = Field(description="Conversational message in user's language")
    prompt: Optional[str] = Field(
        None, description="Image generation prompt from PromptGenerationAgent"
    )
    generate_image: bool = Field(description="Whether to generate an image")
    image_model: Optional[str] = Field(
        None,
        description="character_from_image if you generate character with an input image | all_themes for all other image generation | null",
    )
