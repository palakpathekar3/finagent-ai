from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend.main import app
from backend.security import auth


@pytest.fixture(autouse=True)
def configure_test_auth(monkeypatch):
    monkeypatch.setattr(
        auth,
        "get_settings",
        lambda: SimpleNamespace(
            internal_api_key=SecretStr(
                "synthetic-integration-test-key"
            )
        ),
    )


client = TestClient(
    app,
    headers={
        "X-API-Key": "synthetic-integration-test-key",
    },
)


def test_legacy_endpoint_retired():
    response = client.post(
        "/api/v1/assistant/chat",
        json={"message": "What is a personal loan?"},
    )

    assert response.status_code == 410

    body = response.json()

    assert body["success"] is False
    assert body["data"] is None
    assert body["error"]["code"] == "ENDPOINT_RETIRED"


def test_legacy_endpoint_cannot_process_sensitive_input():
    response = client.post(
        "/api/v1/assistant/chat",
        json={"message": "My OTP is 123456"},
    )

    assert response.status_code == 410
    assert "123456" not in response.text


def test_protected_endpoint_blocks_sensitive_input():
    response = client.post(
        "/api/v1/agents/chat",
        json={"message": "My OTP is 123456"},
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert data["safety"]["is_safe"] is False
    assert data["requires_human"] is True
    assert data["total_tokens"] == 0
    assert data["sources"] == []
    assert data["enquiry_data"] == {}
    assert data["lead_data"] == {}
    assert "123456" not in response.text
