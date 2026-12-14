from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend.main import app
from backend.security import auth

TEST_KEY = "synthetic-integration-test-key"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        auth,
        "get_settings",
        lambda: SimpleNamespace(
            internal_api_key=SecretStr(TEST_KEY)
        ),
    )

    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/v1/enquiries",
        "/api/v1/leads",
        "/api/v1/documents",
        "/api/v1/evaluations",
        "/api/v1/evaluations/latest",
    ],
)
def test_protected_routes_require_auth(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 401


def test_agent_requires_authentication(client):
    response = client.post(
        "/api/v1/agents/chat",
        json={"message": "Hello"},
    )

    assert response.status_code == 401


def test_agent_rejects_invalid_key(client):
    response = client.post(
        "/api/v1/agents/chat",
        headers={"X-API-Key": "invalid-test-key"},
        json={"message": "Hello"},
    )

    assert response.status_code == 401


def test_authenticated_agent_safety(client):
    response = client.post(
        "/api/v1/agents/chat",
        headers={"X-API-Key": TEST_KEY},
        json={"message": "My OTP is 123456"},
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert data["safety"]["is_safe"] is False
    assert data["requires_human"] is True
    assert data["total_tokens"] == 0


def test_public_health_without_auth(client):
    response = client.get("/health")

    assert response.status_code == 200


def test_authenticated_legacy_endpoint_retired(client):
    response = client.post(
        "/api/v1/assistant/chat",
        headers={"X-API-Key": TEST_KEY},
        json={"message": "What is a personal loan?"},
    )

    assert response.status_code == 410
