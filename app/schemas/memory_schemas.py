"""Schemas for the Memory Agents"""

from typing import Optional

from pydantic import BaseModel, Field

# ========== Game Memory ==========


class DeckRules(BaseModel):
    """Rules for the deck"""

    setup: list[str] = Field(default_factory=list, description="Setup instructions")
    turn_structure: list[str] = Field(default_factory=list, description="Turn order and structure")
    win_conditions: list[str] = Field(default_factory=list, description="How to win")
    lose_conditions: list[str] = Field(default_factory=list, description="How to lose")
    special_rules: list[str] = Field(default_factory=list, description="Special game rules")


class Mechanic(BaseModel):
    """Game mechanic"""

    name: str = Field(description="Mechanic name")
    description: str = Field(description="What the mechanic does")
    applies_to: list[str] = Field(
        default_factory=list, description="What cards/situations this applies to"
    )


class DeckMemory(BaseModel):
    """Deck memory"""

    rules: Optional[DeckRules] = Field(None, description="Game rules")
    mechanics: list[Mechanic] = Field(default_factory=list, description="Game mechanics")
    design_philosophy: str = Field(default="", description="Overall design philosophy")


class CardMemory(BaseModel):
    """Card memory"""

    concept: str = Field(default="", description="Card concept/theme")
    narrative: str = Field(default="", description="Card story/lore")
    mechanics_link: str = Field(default="", description="How mechanics work on this card")
    related_cards: list[str] = Field(default_factory=list, description="Related card IDs")


class GameMemory(BaseModel):
    """Game memory - can be Card or Deck"""

    # Card fields
    concept: Optional[str] = None
    narrative: Optional[str] = None
    mechanics_link: Optional[str] = None
    related_cards: Optional[list[str]] = None

    # Deck fields
    rules: Optional[DeckRules] = None
    mechanics: Optional[list[Mechanic]] = None
    design_philosophy: Optional[str] = None


# ========== User Memory ==========


class UserMemory(BaseModel):
    """User memory"""

    user_context: str = Field(default="", description="User background/context")
    preferences: list[str] = Field(default_factory=list, description="User preferences")


# ========== Global Output ==========


class MemoryUpdate(BaseModel):
    """Result of the memory update"""

    was_modified: bool = Field(description="True if any memory was updated")
    updated_game_memory: Optional[GameMemory] = Field(None, description="Updated game memory")
    updated_user_memory: Optional[UserMemory] = Field(None, description="Updated user memory")
