"""Unit tests for app/callbacks/clean_json_callback.py"""

import json
from unittest.mock import MagicMock, patch

import pytest

from app.callbacks.clean_json_callback import (
    clean_json_output_callback_agent,
    extract_json_from_text,
)


def _make_llm_response(text: str = None, function_call=None):
    part = MagicMock()
    part.text = text
    part.function_call = function_call
    content = MagicMock()
    content.parts = [part]
    response = MagicMock()
    response.content = content
    response.grounding_metadata = None
    response.error_message = None
    return response


def _make_callback_context(agent_name: str = "TestAgent"):
    ctx = MagicMock()
    ctx.agent_name = agent_name
    return ctx


# ---------------------------------------------------------------------------
# extract_json_from_text
# ---------------------------------------------------------------------------


def test_extract_pure_json_unchanged():
    """
    Given a string that is already valid JSON
    When extract_json_from_text is called
    Then the original JSON is returned verbatim
    """
    result = extract_json_from_text('{"key": "value"}')
    assert json.loads(result) == {"key": "value"}


def test_extract_json_wrapped_in_markdown_code_block():
    """
    Given JSON wrapped in a ```json ... ``` code block
    When extract_json_from_text is called
    Then the markdown fences are stripped and valid JSON is returned
    """
    result = extract_json_from_text('```json\n{"response": "hello"}\n```')
    assert json.loads(result) == {"response": "hello"}


def test_extract_json_wrapped_in_plain_code_block():
    """
    Given JSON wrapped in a plain ``` ... ``` code block (no language tag)
    When extract_json_from_text is called
    Then the fences are stripped and valid JSON is returned
    """
    result = extract_json_from_text('```\n{"foo": 42}\n```')
    assert json.loads(result) == {"foo": 42}


def test_extract_json_preceded_by_prose():
    """
    Given text that starts with prose followed by a JSON object
    When extract_json_from_text is called
    Then only the JSON part is extracted
    """
    result = extract_json_from_text('Here is the result:\n{"status": "ok"}')
    assert json.loads(result) == {"status": "ok"}


def test_extract_json_followed_by_prose():
    """
    Given text that contains a JSON object followed by trailing prose
    When extract_json_from_text is called
    Then the JSON is extracted and trailing text is dropped
    """
    result = extract_json_from_text('{"score": 9} — that is all.')
    assert json.loads(result) == {"score": 9}


def test_extract_nested_json_object():
    """
    Given a JSON object containing nested objects
    When extract_json_from_text is called
    Then the full nested structure is preserved
    """
    result = extract_json_from_text('{"a": {"b": {"c": 3}}}')
    assert json.loads(result) == {"a": {"b": {"c": 3}}}


def test_extract_json_with_array_value():
    """
    Given a JSON object that has an array as a value
    When extract_json_from_text is called
    Then the array value is preserved
    """
    result = extract_json_from_text('{"items": [1, 2, 3]}')
    assert json.loads(result) == {"items": [1, 2, 3]}


def test_extract_handles_surrounding_whitespace():
    """
    Given valid JSON with surrounding whitespace
    When extract_json_from_text is called
    Then whitespace is handled and JSON is returned correctly
    """
    result = extract_json_from_text('   \n  {"x": 1}  \n  ')
    assert json.loads(result) == {"x": 1}


def test_extract_raises_value_error_when_no_json():
    """
    Given a plain text string with no JSON object
    When extract_json_from_text is called
    Then a ValueError is raised
    """
    with pytest.raises(ValueError):
        extract_json_from_text("This is just plain text with no JSON.")


def test_extract_raises_when_braces_unmatched():
    """
    Given a string with an opening brace but no closing brace
    When extract_json_from_text is called
    Then an exception is raised
    """
    with pytest.raises(Exception):
        extract_json_from_text('{"key": "value"')


def test_extract_raises_when_only_closing_brace():
    """
    Given a string with only a closing brace and no opening brace
    When extract_json_from_text is called
    Then a ValueError is raised because first_brace == -1
    """
    with pytest.raises(ValueError):
        extract_json_from_text("no open brace here }")


def test_extract_raises_for_empty_string():
    """
    Given an empty string
    When extract_json_from_text is called
    Then a ValueError is raised
    """
    with pytest.raises(ValueError):
        extract_json_from_text("")


# ---------------------------------------------------------------------------
# clean_json_output_callback_agent
# ---------------------------------------------------------------------------


def test_callback_returns_none_when_response_has_no_content():
    """
    Given an LlmResponse with no content
    When clean_json_output_callback_agent is called
    Then None is returned
    """
    ctx = _make_callback_context()
    response = MagicMock()
    response.content = None
    assert clean_json_output_callback_agent(ctx, response) is None


def test_callback_returns_none_when_content_has_no_parts():
    """
    Given an LlmResponse whose content has an empty parts list
    When clean_json_output_callback_agent is called
    Then None is returned
    """
    ctx = _make_callback_context()
    response = MagicMock()
    response.content.parts = []
    assert clean_json_output_callback_agent(ctx, response) is None


def test_callback_returns_none_when_first_part_is_function_call():
    """
    Given a response whose first part is a function call (tool use)
    When clean_json_output_callback_agent is called
    Then None is returned so tool calls are not modified
    """
    ctx = _make_callback_context()
    response = _make_llm_response(text=None, function_call=MagicMock())
    assert clean_json_output_callback_agent(ctx, response) is None


def test_callback_returns_none_when_text_is_already_valid_json():
    """
    Given a response whose text is already valid JSON
    When clean_json_output_callback_agent is called
    Then None is returned (no cleaning needed)
    """
    ctx = _make_callback_context()
    response = _make_llm_response(text='{"key": "value"}')
    assert clean_json_output_callback_agent(ctx, response) is None


def test_callback_returns_none_when_first_part_has_no_text():
    """
    Given a response where first part has text=None and no function call
    When clean_json_output_callback_agent is called
    Then None is returned
    """
    ctx = _make_callback_context()
    response = _make_llm_response(text=None)
    response.content.parts[0].function_call = None
    assert clean_json_output_callback_agent(ctx, response) is None


def test_callback_returns_modified_response_when_json_wrapped_in_markdown():
    """
    Given a response with JSON wrapped in ```json ... ``` markdown fences
    When clean_json_output_callback_agent is called
    Then a new LlmResponse is returned with clean JSON
    """
    ctx = _make_callback_context()
    response = _make_llm_response(text='```json\n{"result": "ok"}\n```')

    with (
        patch("app.callbacks.clean_json_callback.LlmResponse") as MockLlmResponse,
        patch("app.callbacks.clean_json_callback.types"),
    ):
        mock_new_response = MagicMock()
        MockLlmResponse.return_value = mock_new_response
        result = clean_json_output_callback_agent(ctx, response)

    assert result is mock_new_response


def test_callback_returns_none_when_text_cannot_be_cleaned():
    """
    Given a response with text that contains no extractable JSON
    When clean_json_output_callback_agent is called
    Then None is returned (error swallowed gracefully)
    """
    ctx = _make_callback_context()
    response = _make_llm_response(text="This is just plain prose with no JSON at all.")
    assert clean_json_output_callback_agent(ctx, response) is None
