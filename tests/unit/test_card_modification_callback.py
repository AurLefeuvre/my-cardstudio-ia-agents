"""Unit tests for app/callbacks/card_modification_callback.py"""

import copy
from unittest.mock import patch

import pytest

from app.callbacks.card_modification_callback import (
    process_card_modification,
    process_custom_elements,
    process_text_formatting,
)
from app.schemas.card_modification_schemas import (
    CardFamilyFormattingAgentResponse,
    CardFamilyFormattingOutputAPI,
    CustomElementOutputAPI,
    DescriptionFormattingAgentResponse,
    DescriptionFormattingOutputAPI,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def simple_formatting_entry():
    return CardFamilyFormattingAgentResponse(text="Fire", bold=True, italic=False, color="#FF0000")


@pytest.fixture
def multi_word_formatting_entry():
    return CardFamilyFormattingAgentResponse(
        text="Fire Dragon", bold=False, italic=True, color="#FF6600"
    )


@pytest.fixture
def template_config():
    return {
        "custom_elements_position": {
            "title-left": {"x": 10, "y": 20},
            "bottom-right": {"x": 100, "y": 200},
        }
    }


@pytest.fixture
def elements_light():
    return {
        "bow_1": {
            "image_path": "/card-resources/elements/Objects/bow_1.png",
            "category": "Objects",
            "brightness": "light",
            "need_overlay_text": True,
        }
    }


@pytest.fixture
def elements_dark():
    return {
        "shield_1": {
            "image_path": "/card-resources/elements/Objects/shield_1.png",
            "category": "Objects",
            "brightness": "dark",
            "need_overlay_text": False,
        }
    }


@pytest.fixture
def sample_deck():
    return {
        "card_metadata": [
            {
                "card_id": "card_001",
                "title": "Fire Dragon",
                "cardFamily": "Fire Dragon Clan",
                "description": "A powerful and fearsome dragon",
            }
        ]
    }


MOCK_ELEMENTS = {
    "bow_1": {
        "image_path": "/card-resources/elements/Objects/bow_1.png",
        "category": "Objects",
        "brightness": "light",
        "need_overlay_text": True,
    }
}

TEMPLATE_CONFIG = {"custom_elements_position": {"title-left": {"x": 10, "y": 20}}}


def _make_custom_element(name, position, x_offset=0, y_offset=0, overlay_text="5"):
    return CustomElementOutputAPI(
        elementName=name,
        position=position,
        overlayText=overlay_text,
        xOffsetcustomElement=x_offset,
        yOffsetcustomElement=y_offset,
    )


# ---------------------------------------------------------------------------
# process_text_formatting
# ---------------------------------------------------------------------------


def test_text_formatting_single_word_returns_correct_index(simple_formatting_entry):
    """
    Given a formatting entry for 'Fire' and source text 'Fire Dragon'
    When process_text_formatting is called
    Then one entry is returned with wordIndex=0
    """
    result = process_text_formatting(
        formatting_list=[simple_formatting_entry],
        source_text="Fire Dragon",
        FormattingClass=CardFamilyFormattingOutputAPI,
    )
    assert len(result) == 1
    assert result[0].text == "Fire"
    assert result[0].wordIndex == 0
    assert result[0].bold is True
    assert result[0].color == "#FF0000"


def test_text_formatting_multi_word_entry_expanded_per_word(multi_word_formatting_entry):
    """
    Given a formatting entry with text 'Fire Dragon' and source text 'Fire Dragon Knight'
    When process_text_formatting is called
    Then two entries are returned, one per word
    """
    result = process_text_formatting(
        formatting_list=[multi_word_formatting_entry],
        source_text="Fire Dragon Knight",
        FormattingClass=CardFamilyFormattingOutputAPI,
    )
    assert len(result) == 2
    assert {e.text for e in result} == {"Fire", "Dragon"}


def test_text_formatting_word_index_matches_position_in_source():
    """
    Given a formatting entry for 'Dragon' and source text 'Fire Dragon Knight'
    When process_text_formatting is called
    Then the returned entry has wordIndex=1
    """
    entry = CardFamilyFormattingAgentResponse(
        text="Dragon", bold=False, italic=False, color="#000000"
    )
    result = process_text_formatting(
        formatting_list=[entry],
        source_text="Fire Dragon Knight",
        FormattingClass=CardFamilyFormattingOutputAPI,
    )
    assert result[0].wordIndex == 1


def test_text_formatting_word_not_in_source_is_skipped():
    """
    Given a formatting entry for a word absent from source_text
    When process_text_formatting is called
    Then the word is skipped and the result list is empty
    """
    entry = CardFamilyFormattingAgentResponse(
        text="Wizard", bold=False, italic=False, color="#000000"
    )
    result = process_text_formatting(
        formatting_list=[entry],
        source_text="Fire Dragon Knight",
        FormattingClass=CardFamilyFormattingOutputAPI,
    )
    assert result == []


def test_text_formatting_empty_list_returns_empty_list():
    result = process_text_formatting(
        formatting_list=[],
        source_text="Fire Dragon",
        FormattingClass=CardFamilyFormattingOutputAPI,
    )
    assert result == []


def test_text_formatting_preserves_italic_and_color():
    entry = CardFamilyFormattingAgentResponse(text="Fire", bold=False, italic=True, color="#AABBCC")
    result = process_text_formatting(
        formatting_list=[entry],
        source_text="Fire Ice",
        FormattingClass=CardFamilyFormattingOutputAPI,
    )
    assert result[0].italic is True
    assert result[0].color == "#AABBCC"


def test_text_formatting_works_with_description_class():
    """
    Given a DescriptionFormattingOutputAPI class
    When process_text_formatting is called
    Then it produces DescriptionFormattingOutputAPI instances with correct wordIndex
    """
    entry = DescriptionFormattingAgentResponse(
        text="strong", bold=True, italic=False, color="#111111"
    )
    result = process_text_formatting(
        formatting_list=[entry],
        source_text="a strong warrior",
        FormattingClass=DescriptionFormattingOutputAPI,
    )
    assert len(result) == 1
    assert isinstance(result[0], DescriptionFormattingOutputAPI)
    assert result[0].wordIndex == 1


# ---------------------------------------------------------------------------
# process_custom_elements
# ---------------------------------------------------------------------------


def test_custom_elements_sets_x_y_from_template(template_config, elements_light):
    """
    Given a custom element at position 'title-left' with base x=10, y=20
    When process_custom_elements is called
    Then elem.x == 10 and elem.y == 20
    """
    elem = _make_custom_element("bow_1", "title-left")
    process_custom_elements([elem], template_config, elements_light)
    assert elem.x == 10
    assert elem.y == 20


def test_custom_elements_applies_xy_offsets(template_config, elements_light):
    """
    Given a custom element with xOffset=5, yOffset=3
    When process_custom_elements is called
    Then elem.x == 15 and elem.y == 23
    """
    elem = _make_custom_element("bow_1", "title-left", x_offset=5, y_offset=3)
    process_custom_elements([elem], template_config, elements_light)
    assert elem.x == 15
    assert elem.y == 23


def test_custom_elements_overlay_color_black_for_light(template_config, elements_light):
    """
    Given an element with brightness='light'
    When process_custom_elements is called
    Then overlayColor is '#000000'
    """
    elem = _make_custom_element("bow_1", "title-left")
    process_custom_elements([elem], template_config, elements_light)
    assert elem.overlayColor == "#000000"


def test_custom_elements_overlay_color_white_for_dark(template_config, elements_dark):
    """
    Given an element with brightness='dark'
    When process_custom_elements is called
    Then overlayColor is '#FFFFFF'
    """
    elem = _make_custom_element("shield_1", "title-left")
    process_custom_elements([elem], template_config, elements_dark)
    assert elem.overlayColor == "#FFFFFF"


def test_custom_elements_overlay_text_none_when_not_needed(template_config, elements_dark):
    """
    Given an element with need_overlay_text=False
    When process_custom_elements is called
    Then overlayText is set to None
    """
    elem = _make_custom_element("shield_1", "title-left", overlay_text="5")
    process_custom_elements([elem], template_config, elements_dark)
    assert elem.overlayText is None


def test_custom_elements_src_set_from_description(template_config, elements_light):
    elem = _make_custom_element("bow_1", "title-left")
    process_custom_elements([elem], template_config, elements_light)
    assert elem.src == "/card-resources/elements/Objects/bow_1.png"


def test_custom_elements_category_set_from_description(template_config, elements_light):
    elem = _make_custom_element("bow_1", "title-left")
    process_custom_elements([elem], template_config, elements_light)
    assert elem.category == "Objects"


def test_custom_elements_id_is_uuid_string(template_config, elements_light):
    elem = _make_custom_element("bow_1", "title-left")
    process_custom_elements([elem], template_config, elements_light)
    assert isinstance(elem.id, str)
    assert len(elem.id) == 36


def test_custom_elements_unknown_element_does_not_raise(template_config, elements_light):
    elem = _make_custom_element("unknown_element", "title-left")
    process_custom_elements([elem], template_config, elements_light)  # must not raise


# ---------------------------------------------------------------------------
# process_card_modification
# ---------------------------------------------------------------------------


@patch("app.callbacks.card_modification_callback.load_elements_description_by_name")
def test_card_modification_returns_none_when_no_metadata_modified(mock_load, sample_deck):
    """
    Given card_metadata_modified is None
    When process_card_modification is called
    Then None is returned
    """
    mock_load.return_value = MOCK_ELEMENTS
    output = {"response": "No changes.", "card_metadata_modified": None}
    result = process_card_modification(output, sample_deck, "card_001", TEMPLATE_CONFIG)
    assert result is None


@patch("app.callbacks.card_modification_callback.load_elements_description_by_name")
def test_card_modification_returns_none_when_card_id_not_found(mock_load, sample_deck):
    """
    Given a card_id that does not exist in deck_metadata
    When process_card_modification is called
    Then None is returned
    """
    mock_load.return_value = MOCK_ELEMENTS
    output = {"response": "Updated.", "card_metadata_modified": {"title": "New Title"}}
    result = process_card_modification(output, sample_deck, "card_999", TEMPLATE_CONFIG)
    assert result is None


@patch("app.callbacks.card_modification_callback.load_elements_description_by_name")
def test_card_modification_applies_title_update(mock_load, sample_deck):
    """
    Given a modification that updates the title
    When process_card_modification is called
    Then the returned card has the new title
    """
    mock_load.return_value = MOCK_ELEMENTS
    deck = copy.deepcopy(sample_deck)
    output = {"response": "Updated title.", "card_metadata_modified": {"title": "Ice Phoenix"}}
    result = process_card_modification(output, deck, "card_001", TEMPLATE_CONFIG)
    assert result is not None
    assert result["title"] == "Ice Phoenix"


@patch("app.callbacks.card_modification_callback.load_elements_description_by_name")
def test_card_modification_processes_card_family_formatting(mock_load, sample_deck):
    """
    Given cardFamilyFormatting for a word present in cardFamily
    When process_card_modification is called
    Then the returned card has cardFamilyFormatting entries with wordIndex set
    """
    mock_load.return_value = MOCK_ELEMENTS
    deck = copy.deepcopy(sample_deck)
    output = {
        "response": "Added formatting.",
        "card_metadata_modified": {
            "cardFamilyFormatting": [
                {"text": "Fire", "bold": True, "italic": False, "color": "#FF0000"}
            ]
        },
    }
    result = process_card_modification(output, deck, "card_001", TEMPLATE_CONFIG)
    assert result is not None
    formatting = result.get("cardFamilyFormatting")
    assert formatting is not None
    assert len(formatting) == 1
    assert formatting[0]["wordIndex"] == 0


@patch("app.callbacks.card_modification_callback.load_elements_description_by_name")
def test_card_modification_processes_description_formatting(mock_load, sample_deck):
    """
    Given descriptionFormatting for a word in description
    When process_card_modification is called
    Then the returned card has descriptionFormatting entries with correct wordIndex
    """
    mock_load.return_value = MOCK_ELEMENTS
    deck = copy.deepcopy(sample_deck)
    output = {
        "response": "Added description formatting.",
        "card_metadata_modified": {
            "descriptionFormatting": [
                {"text": "powerful", "bold": True, "italic": False, "color": "#0000FF"}
            ]
        },
    }
    result = process_card_modification(output, deck, "card_001", TEMPLATE_CONFIG)
    assert result is not None
    formatting = result.get("descriptionFormatting")
    assert formatting is not None
    assert formatting[0]["wordIndex"] == 1  # "A powerful ..." → index 1
