import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.security import api_rate_limiter
from backend.security.api_rate_limiter import SlidingWindowRateLimiter
from backend.security.rate_limit_middleware import RateLimitMiddleware


def test_requests_within_limit():
    limiter = SlidingWindowRateLimiter(limit=2)

    assert limiter.check("client-a") == (True, 0)
    assert limiter.check("client-a") == (True, 0)


def test_excessive_requests_blocked():
    limiter = SlidingWindowRateLimiter(limit=1)

    limiter.check("client-a")
    allowed, retry_after = limiter.check("client-a")

    assert allowed is False
    assert 1 <= retry_after <= 60


def test_clients_are_isolated():
    limiter = SlidingWindowRateLimiter(limit=1)

    assert limiter.check("client-a")[0] is True
    assert limiter.check("client-a")[0] is False
    assert limiter.check("client-b")[0] is True


def test_window_expiration(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        api_rate_limiter,
        "monotonic",
        lambda: clock[0],
    )

    limiter = SlidingWindowRateLimiter(limit=1)

    assert limiter.check("client-a")[0] is True
    assert limiter.check("client-a")[0] is False

    clock[0] = 161.0

    assert limiter.check("client-a")[0] is True


def test_invalid_limit():
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(limit=0)


def test_client_storage_is_bounded():
    limiter = SlidingWindowRateLimiter(
        limit=1,
        max_clients=2,
    )

    assert limiter.check("client-a")[0] is True
    assert limiter.check("client-b")[0] is True
    assert limiter.check("client-c")[0] is False
    assert len(limiter.requests) == 2


@pytest.fixture
def client():
    app = FastAPI()

    app.add_middleware(
        RateLimitMiddleware,
        chat_limit=2,
        general_limit=3,
    )

    @app.post("/api/v1/agents/chat")
    def chat():
        return {"status": "ok"}

    @app.get("/api/v1/leads")
    def leads():
        return {"status": "ok"}

    @app.get("/health")
    def health():
        return {"status": "healthy"}

    return TestClient(app)


def test_chat_endpoint_rate_limit(client):
    for _ in range(2):
        response = client.post("/api/v1/agents/chat")
        assert response.status_code == 200

    response = client.post("/api/v1/agents/chat")

    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) >= 1
    assert response.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"


def test_general_endpoint_rate_limit(client):
    for _ in range(3):
        assert client.get("/api/v1/leads").status_code == 200

    assert client.get("/api/v1/leads").status_code == 429


def test_health_endpoint_exempt(client):
    for _ in range(20):
        assert client.get("/health").status_code == 200


def test_chat_and_general_limits_are_separate(client):
    for _ in range(2):
        client.post("/api/v1/agents/chat")

    assert client.post("/api/v1/agents/chat").status_code == 429
    assert client.get("/api/v1/leads").status_code == 200


def test_options_does_not_consume_chat_limit(client):
    for _ in range(5):
        client.options("/api/v1/agents/chat")

    assert client.post("/api/v1/agents/chat").status_code == 200
    assert client.post("/api/v1/agents/chat").status_code == 200
    assert client.post("/api/v1/agents/chat").status_code == 429
