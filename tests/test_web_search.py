
import pytest
from unittest.mock import patch, MagicMock

from pydantic import ValidationError

from src.research_agent.tools.web_search import (
    WebSearchTool,
    SearchResult,
)


@pytest.fixture
def search_tool():
    return WebSearchTool()


# 1. Successful search returns structured results
@patch("src.research_agent.tools.web_search.DDGS")
def test_successful_search(mock_ddgs, search_tool):

    mock_ddgs.return_value.text.return_value = [
        {
            "title": "Small Language Models",
            "href": "https://example.com/slm",
            "body": "Introduction to small language models"
        },
        {
            "title": "LLM Research",
            "href": "https://example.com/llm",
            "body": "Recent research on LLMs"
        }
    ]

    results = search_tool.search("small language models", 2)

    assert len(results) == 2
    assert all(isinstance(result, SearchResult) for result in results)
    assert results[0].title == "Small Language Models"
    assert str(results[0].url) == "https://example.com/slm"
    assert results[0].snippet == "Introduction to small language models"


# 2. Empty query raises ValidationError
def test_search_with_empty_query(search_tool):

    with pytest.raises(ValidationError):
        search_tool.search("")


# 3. Whitespace-only query raises ValidationError
def test_search_with_whitespace_query(search_tool):

    with pytest.raises(ValidationError):
        search_tool.search("   ")


# 4. Invalid max_results raises ValidationError
@pytest.mark.parametrize("max_results", [0, 11, -1])
def test_search_with_invalid_max_results(search_tool, max_results):

    with pytest.raises(ValidationError):
        search_tool.search("small language models", max_results)


# 5. Provider failure raises RuntimeError
@patch("src.research_agent.tools.web_search.DDGS")
def test_search_when_provider_fails(mock_ddgs, search_tool):

    mock_ddgs.return_value.text.side_effect = Exception(
        "DuckDuckGo unavailable"
    )

    with pytest.raises(RuntimeError, match="Web search execution failed"):
        search_tool.search("small language models")


# 6. Empty search response returns an empty list
@patch("src.research_agent.tools.web_search.DDGS")
def test_search_with_no_results(mock_ddgs, search_tool):

    mock_ddgs.return_value.text.return_value = []

    results = search_tool.search("small language models")

    assert results == []


# 7. Malformed result is skipped
@patch("src.research_agent.tools.web_search.DDGS")
def test_search_skips_malformed_result(mock_ddgs, search_tool):

    mock_ddgs.return_value.text.return_value = [
        {
            "title": "Valid result",
            "href": "https://example.com/valid",
            "body": "Valid description"
        },
        {
            "title": "Invalid result",
            "body": "Missing URL"
        }
    ]

    results = search_tool.search("small language models")

    assert len(results) == 1
    assert results[0].title == "Valid result"


# 8. Valid results are retained when mixed with malformed results
@patch("src.research_agent.tools.web_search.DDGS")
def test_search_with_mixed_valid_and_invalid_results(
    mock_ddgs, search_tool
):

    mock_ddgs.return_value.text.return_value = [
        {
            "title": "Valid result 1",
            "href": "https://example.com/1",
            "body": "Description 1"
        },
        {
            "title": "Invalid result",
            "href": "not-a-valid-url",
            "body": "Invalid URL"
        },
        {
            "title": "Valid result 2",
            "href": "https://example.com/2",
            "body": "Description 2"
        }
    ]

    results = search_tool.search("small language models")

    assert len(results) == 2
    assert results[0].title == "Valid result 1"
    assert results[1].title == "Valid result 2"
