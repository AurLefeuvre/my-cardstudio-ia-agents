"""Schemas for the ADK Conversational Image Agent"""

from typing import Any, Optional

from pydantic import BaseModel, Field


class Message(BaseModel):
    """Single message in conversation history"""

    role: str = Field(description="Message role (user or assistant)")
    content: str = Field(description="Message content")


class ChatRequest(BaseModel):
    """Request payload for chat endpoint"""

    messages: list[Message] = Field(description="Conversation history")
    message_context: str = Field(description="App page from where the message was requested")
    message_run_button: str = Field(description="Button context that triggered the request")
    current_card_base64: str = Field(description="Base64 encoded current card image")
    current_card_id: str = Field(description="ID of the current card being edited")
    current_deck_metadata: str = Field(description="JSON string of deck metadata")
    user_memory: str = Field(description="JSON string of user memory")
    user_firstname: str = Field(description="Name of the user")
    image_generation_source: Optional[str] = Field(None, description="Source for image generation")
    face_base64: Optional[str] = Field(
        None, description="Base64 encoded face image for portrait generation"
    )
    max_history: Optional[int] = Field(
        default=10, description="Maximum number of messages to include in history"
    )
    ask_create_rules: bool = Field(
        default=False, description="Whether to ask the user if they want to create rules"
    )
    template_config: Optional[str] = Field(
        None, description="JSON string of template configuration"
    )


class ChatResponse(BaseModel):
    """Response payload for chat endpoint"""

    response: str = Field(description="Assistant's text response")
    prompt: Optional[str] = Field(None, description="Image generation prompt if applicable")
    image_model: Optional[str] = Field(
        None,
        description="character_from_image if you generate character with an input image  all_themes for all other image generation",
    )
    generate_image: bool = Field(description="Whether to generate an image")
    deck_metadata: dict[str, Any] = Field(description="Updated deck metadata")
    user_memory: Optional[dict[str, Any]] = Field(default=None, description="Updated user memory")
    is_deck_modified: bool = Field(description="Whether deck metadata was modified")
    is_user_modified: bool = Field(description="Whether user memory was modified")
    has_modification_card_proposal: bool = Field(
        default=False, description="Whether a card modification was proposed"
    )
    card_metadata_modified: Optional[dict[str, Any]] = Field(
        None, description="Modified card metadata if modifications were made"
    )
    card_list: Optional[list[dict[str, str]]] = Field(None, description="List of card ideas")
    has_card_list_idea: bool = Field(description="Whether you have card idea list")
