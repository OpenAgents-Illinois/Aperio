from unittest.mock import patch, MagicMock
from aperio.llm.client import LLMClient


def test_complete_returns_string():
    client = LLMClient()
    with patch.object(client, "_chat") as mock_chat:
        mock_chat.return_value = "Hello, world!"
        result = client.complete("Say hello")
    assert result == "Hello, world!"


def test_complete_json_parses_response():
    client = LLMClient()
    with patch.object(client, "_chat") as mock_chat:
        mock_chat.return_value = '{"key": "value"}'
        result = client.complete_json("Return JSON")
    assert result == {"key": "value"}


def test_complete_json_strips_markdown_fences():
    client = LLMClient()
    with patch.object(client, "_chat") as mock_chat:
        mock_chat.return_value = '```json\n{"key": "value"}\n```'
        result = client.complete_json("Return JSON")
    assert result == {"key": "value"}
