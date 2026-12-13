"""Schemas for the Game Rules Agent"""

from typing import Optional

from pydantic import BaseModel, Field


class GameRulesResponse(BaseModel):
    """Response for the Game Rules Agent"""

    response: str = Field(description="Natural language response helping the user with game rules")
    title: Optional[str] = Field(default=None, description="Title of the card")
    description: Optional[str] = Field(default=None, description="Description of the card")
    card_family: Optional[str] = Field(default=None, description="Family of the card")
