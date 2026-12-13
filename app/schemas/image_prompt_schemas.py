"""Schemas for the Image Prompt Creator Agent"""

from pydantic import BaseModel, Field


class ImagePromptResponse(BaseModel):
    """Response for the Image Prompt Creator Agent"""

    prompt: str = Field(
        description="prompt from prompt_template_persons or prompt_template_objects tools"
    )
    generate_image: bool = Field(default=True, description="Always true when prompt is generated")
    prompt_description: str = Field(
        description="Natural description in user's language (character, place, atmosphere, action) without style/artist/camera details"
    )
    image_model: str = Field(
        description="character_from_image if you generate character with an input image  all_themes for all other image generation"
    )
