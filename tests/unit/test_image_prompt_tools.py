"""Unit tests for app/tools/image_prompt_tools.py"""

from unittest.mock import MagicMock

from app.tools.image_prompt_tools import (
    image_prompt_template_objects,
    image_prompt_template_persons,
)


def _make_tool_context(has_face_base64: bool) -> MagicMock:
    ctx = MagicMock()
    ctx.state = {"has_face_base64": has_face_base64}
    return ctx


# ---------------------------------------------------------------------------
# image_prompt_template_persons
# ---------------------------------------------------------------------------


def test_persons_returns_string():
    ctx = _make_tool_context(has_face_base64=False)
    result = image_prompt_template_persons(ctx, description="a brave warrior", gender="male")
    assert isinstance(result, str)


def test_persons_contains_description():
    ctx = _make_tool_context(has_face_base64=False)
    result = image_prompt_template_persons(ctx, description="a brave warrior", gender="male")
    assert "a brave warrior" in result


def test_persons_contains_gender():
    ctx = _make_tool_context(has_face_base64=False)
    result = image_prompt_template_persons(ctx, description="elf archer", gender="female")
    assert "female" in result


def test_persons_contains_technical_params():
    ctx = _make_tool_context(has_face_base64=False)
    result = image_prompt_template_persons(ctx, description="knight", gender="male")
    assert "cinematic lighting" in result
    assert "artstation" in result


def test_persons_with_face_uses_portrait_prefix():
    """
    Given has_face_base64=True
    When generating a person prompt
    Then the prompt includes 'close-up portrait'
    """
    ctx = _make_tool_context(has_face_base64=True)
    result = image_prompt_template_persons(ctx, description="wizard", gender="male")
    assert "close-up portrait" in result


def test_persons_without_face_does_not_use_portrait_prefix():
    """
    Given has_face_base64=False
    When generating a person prompt
    Then 'close-up portrait' is NOT in the result
    """
    ctx = _make_tool_context(has_face_base64=False)
    result = image_prompt_template_persons(ctx, description="wizard", gender="male")
    assert "close-up portrait" not in result


# ---------------------------------------------------------------------------
# image_prompt_template_objects
# ---------------------------------------------------------------------------


def test_objects_returns_string():
    result = image_prompt_template_objects(description="an ancient castle")
    assert isinstance(result, str)


def test_objects_contains_description():
    result = image_prompt_template_objects(description="a glowing sword")
    assert "a glowing sword" in result


def test_objects_contains_technical_params():
    result = image_prompt_template_objects(description="dragon egg")
    assert "digital painting" in result
    assert "artstation" in result


def test_objects_no_portrait_language():
    result = image_prompt_template_objects(description="treasure chest")
    assert "portrait" not in result
    assert "close-up" not in result
