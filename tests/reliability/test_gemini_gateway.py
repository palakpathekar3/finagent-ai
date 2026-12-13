from unittest.mock import MagicMock, Mock

import pytest

from backend.reliability import gemini_gateway


@pytest.fixture
def mock_client(monkeypatch):
    client = MagicMock()

    client.__enter__.return_value = client

    monkeypatch.setattr(
        gemini_gateway,
        "create_gemini_client",
        lambda: client,
    )

    monkeypatch.setattr(
        gemini_gateway,
        "execute_with_retry",
        lambda operation, **kwargs: operation(),
    )

    return client


def test_generation_gateway(mock_client):
    response = Mock(text="Test answer")

    mock_client.models.generate_content.return_value = (
        response
    )

    result = gemini_gateway.generate_content(
        model="test-model",
        contents="Test question",
        config=None,
    )

    assert result is response

    mock_client.models.generate_content.assert_called_once_with(
        model="test-model",
        contents="Test question",
        config=None,
    )


def test_embedding_gateway(mock_client):
    response = Mock()

    mock_client.models.embed_content.return_value = (
        response
    )

    result = gemini_gateway.embed_content(
        model="test-embedding-model",
        contents=["Test document"],
        config=None,
    )

    assert result is response

    mock_client.models.embed_content.assert_called_once_with(
        model="test-embedding-model",
        contents=["Test document"],
        config=None,
    )


def test_generation_uses_retry_manager(monkeypatch):
    retry = Mock(return_value="generated")

    monkeypatch.setattr(
        gemini_gateway,
        "execute_with_retry",
        retry,
    )

    result = gemini_gateway.generate_content(
        model="test-model",
        contents="Hello",
        config=None,
    )

    assert result == "generated"
    assert retry.call_count == 1
    assert retry.call_args.kwargs["max_attempts"] == 2


def test_embedding_uses_retry_manager(monkeypatch):
    retry = Mock(return_value="embedded")

    monkeypatch.setattr(
        gemini_gateway,
        "execute_with_retry",
        retry,
    )

    result = gemini_gateway.embed_content(
        model="test-model",
        contents=["Hello"],
        config=None,
    )

    assert result == "embedded"
    assert retry.call_count == 1
    assert retry.call_args.kwargs["max_attempts"] == 2
