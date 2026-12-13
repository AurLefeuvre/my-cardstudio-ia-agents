"""Unit tests for Pydantic schemas — no mocking required."""

import pytest
from pydantic import ValidationError

from app.schemas.faceimage_schemas import FaceImageAnalysis
from app.schemas.memory_schemas import (
    CardMemory,
    DeckMemory,
    DeckRules,
    GameMemory,
    Mechanic,
    MemoryUpdate,
    UserMemory,
)
from app.schemas.router_schemas import RouterResponse

# ---------------------------------------------------------------------------
# FaceImageAnalysis
# ---------------------------------------------------------------------------


def test_face_image_analysis_valid_full():
    obj = FaceImageAnalysis(
        have_faceimage=True,
        gender="woman",
        person_is_alone_in_photo=True,
        face_visibility=True,
        is_real_photo=True,
    )
    assert obj.have_faceimage is True
    assert obj.gender == "woman"


def test_face_image_analysis_gender_none_when_omitted():
    obj = FaceImageAnalysis(
        have_faceimage=False,
        person_is_alone_in_photo=False,
        face_visibility=False,
        is_real_photo=False,
    )
    assert obj.gender is None


def test_face_image_analysis_invalid_gender_raises():
    """
    Given an invalid gender value
    When constructing FaceImageAnalysis
    Then a ValidationError is raised
    """
    with pytest.raises(ValidationError):
        FaceImageAnalysis(
            have_faceimage=True,
            gender="alien",
            person_is_alone_in_photo=True,
            face_visibility=True,
            is_real_photo=True,
        )


def test_face_image_analysis_missing_required_field_raises():
    with pytest.raises(ValidationError):
        FaceImageAnalysis(have_faceimage=True)  # missing several required fields


# ---------------------------------------------------------------------------
# DeckRules
# ---------------------------------------------------------------------------


def test_deck_rules_defaults_to_empty_lists():
    rules = DeckRules()
    assert rules.setup == []
    assert rules.win_conditions == []
    assert rules.special_rules == []


def test_deck_rules_with_values():
    rules = DeckRules(
        setup=["Place cards face down"],
        win_conditions=["Empty your hand first"],
    )
    assert len(rules.setup) == 1
    assert rules.win_conditions[0] == "Empty your hand first"


# ---------------------------------------------------------------------------
# Mechanic
# ---------------------------------------------------------------------------


def test_mechanic_required_fields():
    m = Mechanic(name="Draw Two", description="Force next player to draw 2 cards")
    assert m.name == "Draw Two"
    assert m.applies_to == []


def test_mechanic_missing_name_raises():
    with pytest.raises(ValidationError):
        Mechanic(description="No name provided")


# ---------------------------------------------------------------------------
# DeckMemory
# ---------------------------------------------------------------------------


def test_deck_memory_all_optional():
    dm = DeckMemory()
    assert dm.rules is None
    assert dm.mechanics == []
    assert dm.design_philosophy == ""


def test_deck_memory_with_nested_rules():
    dm = DeckMemory(
        rules=DeckRules(win_conditions=["Score 10 points"]),
        design_philosophy="Fast-paced combat",
    )
    assert dm.rules.win_conditions[0] == "Score 10 points"
    assert dm.design_philosophy == "Fast-paced combat"


# ---------------------------------------------------------------------------
# CardMemory
# ---------------------------------------------------------------------------


def test_card_memory_defaults():
    cm = CardMemory()
    assert cm.concept == ""
    assert cm.related_cards == []


def test_card_memory_with_values():
    cm = CardMemory(concept="Fire elemental", related_cards=["card_002", "card_003"])
    assert cm.concept == "Fire elemental"
    assert len(cm.related_cards) == 2


# ---------------------------------------------------------------------------
# GameMemory
# ---------------------------------------------------------------------------


def test_game_memory_all_optional():
    gm = GameMemory()
    assert gm.concept is None
    assert gm.rules is None
    assert gm.mechanics is None


def test_game_memory_as_card_memory():
    gm = GameMemory(concept="Dragon card", narrative="Ancient fire beast", related_cards=[])
    assert gm.concept == "Dragon card"
    assert gm.rules is None


def test_game_memory_as_deck_memory():
    gm = GameMemory(
        rules=DeckRules(setup=["Shuffle deck"]),
        design_philosophy="Strategy",
    )
    assert gm.rules.setup[0] == "Shuffle deck"
    assert gm.concept is None


# ---------------------------------------------------------------------------
# UserMemory
# ---------------------------------------------------------------------------


def test_user_memory_defaults():
    um = UserMemory()
    assert um.user_context == ""
    assert um.preferences == []


def test_user_memory_with_values():
    um = UserMemory(user_context="Likes UNO", preferences=["fast games", "card games"])
    assert um.user_context == "Likes UNO"
    assert len(um.preferences) == 2


# ---------------------------------------------------------------------------
# MemoryUpdate
# ---------------------------------------------------------------------------


def test_memory_update_not_modified():
    mu = MemoryUpdate(was_modified=False)
    assert mu.was_modified is False
    assert mu.updated_game_memory is None
    assert mu.updated_user_memory is None


def test_memory_update_with_user_memory():
    mu = MemoryUpdate(
        was_modified=True,
        updated_user_memory=UserMemory(preferences=["strategy"]),
    )
    assert mu.was_modified is True
    assert mu.updated_user_memory.preferences == ["strategy"]


def test_memory_update_missing_required_field_raises():
    with pytest.raises(ValidationError):
        MemoryUpdate()  # was_modified is required


# ---------------------------------------------------------------------------
# RouterResponse
# ---------------------------------------------------------------------------


def test_router_response_valid():
    r = RouterResponse(response="Bonjour, comment puis-je vous aider ?")
    assert r.response == "Bonjour, comment puis-je vous aider ?"


def test_router_response_missing_field_raises():
    with pytest.raises(ValidationError):
        RouterResponse()
