from types import SimpleNamespace

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend.security import auth


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        auth,
        "get_settings",
        lambda: SimpleNamespace(
            internal_api_key=SecretStr("synthetic-test-key")
        ),
    )

    app = FastAPI()

    @app.get(
        "/protected",
        dependencies=[Depends(auth.require_api_key)],
    )
    def protected():
        return {"status": "authorized"}

    @app.get("/health")
    def health():
        return {"status": "healthy"}

    return TestClient(app)


def test_valid_api_key(client):
    response = client.get(
        "/protected",
        headers={"X-API-Key": "synthetic-test-key"},
    )

    assert response.status_code == 200


def test_missing_api_key(client):
    response = client.get("/protected")

    assert response.status_code == 401


def test_invalid_api_key(client):
    response = client.get(
        "/protected",
        headers={"X-API-Key": "incorrect-key"},
    )

    assert response.status_code == 401


def test_invalid_key_not_exposed(client):
    response = client.get(
        "/protected",
        headers={"X-API-Key": "incorrect-key"},
    )

    assert "incorrect-key" not in response.text
    assert "synthetic-test-key" not in response.text


def test_missing_server_configuration(client, monkeypatch):
    monkeypatch.setattr(
        auth,
        "get_settings",
        lambda: SimpleNamespace(internal_api_key=None),
    )

    response = client.get("/protected")

    assert response.status_code == 503


def test_empty_server_key(client, monkeypatch):
    monkeypatch.setattr(
        auth,
        "get_settings",
        lambda: SimpleNamespace(
            internal_api_key=SecretStr("")
        ),
    )

    response = client.get("/protected")

    assert response.status_code == 503


def test_health_endpoint_remains_public(client):
    response = client.get("/health")

    assert response.status_code == 200
