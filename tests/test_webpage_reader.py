
import pytest
import httpx

from unittest.mock import patch, Mock
from pydantic import ValidationError

from src.research_agent.tools.webpage_reader import (
    WebpageReaderTool,
    WebpageContent
)


@pytest.fixture
def reader():
    return WebpageReaderTool()


# 1. Successful webpage retrieval
@patch("src.research_agent.tools.webpage_reader.httpx.get")
def test_successful_webpage_retrieval(mock_get, reader):

    mock_response = Mock()
    mock_response.text = """
        <html>
            <head><title>Small Language Models</title></head>
            <body>
                <nav>Navigation</nav>
                <h1>Introduction</h1>
                <p>Small language models are efficient.</p>
                <script>unwanted_script()</script>
            </body>
        </html>
    """
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    result = reader.read("https://example.com/slm")

    assert isinstance(result, WebpageContent)
    assert result.title == "Small Language Models"
    assert "Small language models are efficient." in result.content
    assert "unwanted_script" not in result.content
    assert "Navigation" not in result.content


# 2. Invalid URL
def test_invalid_url(reader):

    with pytest.raises(ValidationError):
        reader.read("not-a-valid-url")


# 3. HTTP status error
@patch("src.research_agent.tools.webpage_reader.httpx.get")
def test_http_error(mock_get, reader):

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = (
        httpx.HTTPStatusError(
            "404 Not Found",
            request=Mock(),
            response=Mock(status_code=404)
        )
    )
    mock_get.return_value = mock_response

    with pytest.raises(RuntimeError, match="HTTP status 404"):
        reader.read("https://example.com/missing")


# 4. Request timeout
@patch("src.research_agent.tools.webpage_reader.httpx.get")
def test_request_timeout(mock_get, reader):

    mock_get.side_effect = httpx.TimeoutException("Request timed out")

    with pytest.raises(RuntimeError, match="timed out"):
        reader.read("https://example.com")


# 5. Empty webpage content
@patch("src.research_agent.tools.webpage_reader.httpx.get")
def test_empty_webpage_content(mock_get, reader):

    mock_response = Mock()
    mock_response.text = "<html><body></body></html>"
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    with pytest.raises(ValueError, match="No readable content"):
        reader.read("https://example.com/empty")


# 6. Network request failure
@patch("src.research_agent.tools.webpage_reader.httpx.get")
def test_network_failure(mock_get, reader):

    mock_get.side_effect = httpx.ConnectError("Connection failed")

    with pytest.raises(RuntimeError, match="Failed to retrieve"):
        reader.read("https://example.com")
