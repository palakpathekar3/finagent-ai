import pytest
from fastapi.testclient import TestClient

from backend.core.config import Settings
from backend.main import app

client = TestClient(app)


def test_localhost_origin_allowed():
    response = client.get(
        "/health",
        headers={"Origin": "http://localhost:3000"},
    )

    assert response.status_code == 200
    assert response.headers[
        "access-control-allow-origin"
    ] == "http://localhost:3000"


def test_untrusted_origin_not_allowed():
    response = client.get(
        "/health",
        headers={"Origin": "https://untrusted.example"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_allowed_preflight_request():
    response = client.options(
        "/api/v1/agents/chat",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200


def test_untrusted_preflight_rejected():
    response = client.options(
        "/api/v1/agents/chat",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400


def test_custom_origins():
    settings = Settings(
        cors_origins="https://demo.example, https://app.example"
    )

    assert settings.allowed_origins == [
        "https://demo.example",
        "https://app.example",
    ]


def test_wildcard_origin_rejected():
    settings = Settings(cors_origins="*")

    with pytest.raises(ValueError):
        _ = settings.allowed_origins
