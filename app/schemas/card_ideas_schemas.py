"""Schemas for the Card Ideas Agent"""

from typing import Optional

from pydantic import BaseModel, Field


class CardIdea(BaseModel):
    """A card idea"""

    card_name: str = Field(description="Name of the card")
    card_description: str = Field(description="Description of the card")


class CardIdeasResponse(BaseModel):
    """Response for the Card Ideas Agent"""

    response: str = Field(description="Natural language response with card ideas")
    card_list: Optional[list[CardIdea]] = Field(default=None, description="List of card ideas")
