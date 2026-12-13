"""Unit tests for app/tools/query_elements_tool.py"""

from unittest.mock import mock_open, patch

import pytest

from app.tools.query_elements_tool import load_elements_catalog, query_custom_elements


def test_load_elements_catalog_reads_json():
    raw = '[{"category": "Objects", "image_name": "x"}]'
    with patch("app.tools.query_elements_tool.open", mock_open(read_data=raw)):
        out = load_elements_catalog()
    assert out == [{"category": "Objects", "image_name": "x"}]


def test_query_custom_elements_filters_by_category():
    sample = [
        {"category": "Objects", "image_name": "a"},
        {"category": "Resources", "image_name": "b"},
    ]
    with patch(
        "app.tools.query_elements_tool.load_elements_catalog",
        return_value=sample,
    ):
        out = query_custom_elements("Objects")
    assert len(out) == 1
    assert out[0]["image_name"] == "a"


def test_query_custom_elements_all_returns_full_catalog():
    sample = [{"category": "Objects", "image_name": "a"}]
    with patch(
        "app.tools.query_elements_tool.load_elements_catalog",
        return_value=sample,
    ):
        out = query_custom_elements("All")
    assert out == sample


@pytest.mark.parametrize(
    "category",
    ["objects", "OBJECTS"],
)
def test_query_custom_elements_category_is_case_insensitive(category):
    sample = [{"category": "Objects", "image_name": "a"}]
    with patch(
        "app.tools.query_elements_tool.load_elements_catalog",
        return_value=sample,
    ):
        out = query_custom_elements(category)
    assert len(out) == 1
