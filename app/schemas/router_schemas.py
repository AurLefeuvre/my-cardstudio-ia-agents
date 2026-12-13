"""Schemas for the Router Agent"""

from pydantic import BaseModel, Field


class RouterResponse(BaseModel):
    """Router response"""

    response: str = Field(description="Conversational message in user's language")
