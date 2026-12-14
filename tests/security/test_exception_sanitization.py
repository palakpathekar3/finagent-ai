import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict

from backend.core.exceptions import register_exception_handlers

SECRET = "synthetic-private-test-value"

app = FastAPI()
register_exception_handlers(app)


class Payload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount: int


@app.get("/http-error")
def http_error():
    raise HTTPException(
        status_code=400,
        detail=SECRET,
    )


@app.post("/validation")
def validation(payload: Payload):
    return payload


@app.get("/internal-error")
def internal_error():
    raise RuntimeError(SECRET)


@app.get("/rate-limit")
def rate_limit():
    raise HTTPException(
        status_code=429,
        detail=SECRET,
        headers={"Retry-After": "60"},
    )


client = TestClient(
    app,
    raise_server_exceptions=False,
)


def test_http_exception_sanitized():
    response = client.get("/http-error")

    assert response.status_code == 400
    assert SECRET not in response.text
    assert response.json()["error"]["code"] == "BAD_REQUEST"


@pytest.mark.parametrize(
    "payload",
    [
        {"amount": SECRET},
        {"amount": 100, SECRET: "value"},
    ],
)
def test_validation_error_sanitized(payload):
    response = client.post("/validation", json=payload)

    assert response.status_code == 422
    assert SECRET not in response.text
    assert response.json()["error"]["field"] is None


def test_internal_error_sanitized(caplog):
    response = client.get("/internal-error")

    assert response.status_code == 500
    assert SECRET not in response.text
    assert SECRET not in caplog.text


def test_retry_after_preserved():
    response = client.get("/rate-limit")

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert SECRET not in response.text


def test_error_response_not_cached():
    response = client.get("/http-error")

    assert response.headers["Cache-Control"] == "no-store"
