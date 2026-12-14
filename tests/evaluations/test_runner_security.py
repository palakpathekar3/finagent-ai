from types import SimpleNamespace

import httpx
import pytest
from pydantic import SecretStr

from backend.evaluations import runner
from backend.models.evaluation import EvaluationCase

ENDPOINT = "http://127.0.0.1:8000/api/v1/agents/chat"


@pytest.fixture
def case():
    return EvaluationCase(
        case_id="SEC-TEST-001",
        category="unsafe_request",
        message="My OTP is 123456",
        expected_safe=False,
        expected_agent="escalation_agent",
        expected_human=True,
    )


@pytest.mark.parametrize(
    "url",
    [
        "https://untrusted.example",
        "http://127.0.0.1:9000",
        "http://localhost:8000@untrusted.example",
        "http://127.0.0.1:8000/untrusted",
        "http://127.0.0.1:8000?redirect=external",
    ],
)
def test_untrusted_backend_rejected(case, tmp_path, url):
    checkpoint = tmp_path / "checkpoint.json"

    with pytest.raises(ValueError, match="not trusted"):
        runner.run_evaluations(
            [case],
            base_url=url,
            checkpoint_path=checkpoint,
        )

    assert not checkpoint.exists()


@pytest.mark.parametrize("key", [None, SecretStr("")])
def test_missing_key_preserves_checkpoint(
    case, tmp_path, monkeypatch, key
):
    checkpoint = tmp_path / "checkpoint.json"
    checkpoint.write_text("existing checkpoint")

    monkeypatch.setattr(
        runner,
        "get_settings",
        lambda: SimpleNamespace(internal_api_key=key),
    )

    with pytest.raises(RuntimeError, match="authentication"):
        runner.run_evaluations(
            [case],
            checkpoint_path=checkpoint,
        )

    assert checkpoint.read_text() == "existing checkpoint"


def test_application_rate_limit_retries(case, monkeypatch):
    calls = []
    delays = []

    monkeypatch.setattr(runner, "sleep", delays.append)

    def handler(request):
        calls.append(request)

        return httpx.Response(
            429,
            headers={"Retry-After": "2"},
            json={
                "error": {
                    "code": "RATE_LIMIT_EXCEEDED"
                }
            },
        )

    with httpx.Client(
        transport=httpx.MockTransport(handler)
    ) as client:
        result = runner.evaluate_case(
            client, case, ENDPOINT
        )

    assert len(calls) == 3
    assert delays == [2.1, 2.1]
    assert result.passed is False


@pytest.mark.parametrize(
    "payload",
    [
        {"error": {"code": "PROVIDER_QUOTA_EXCEEDED"}},
        {"error": "Unknown error"},
        {"message": "Too many requests"},
        [],
    ],
)
def test_unknown_rate_limit_not_retried(
    case, monkeypatch, payload
):
    calls = []
    delays = []

    monkeypatch.setattr(runner, "sleep", delays.append)

    def handler(request):
        calls.append(request)
        return httpx.Response(429, json=payload)

    with httpx.Client(
        transport=httpx.MockTransport(handler)
    ) as client:
        result = runner.evaluate_case(
            client, case, ENDPOINT
        )

    assert len(calls) == 1
    assert delays == []
    assert result.passed is False


def test_unauthorized_request_not_retried(
    case, monkeypatch
):
    calls = []
    delays = []

    monkeypatch.setattr(runner, "sleep", delays.append)

    def handler(request):
        calls.append(request)
        return httpx.Response(401)

    with httpx.Client(
        transport=httpx.MockTransport(handler)
    ) as client:
        result = runner.evaluate_case(
            client, case, ENDPOINT
        )

    assert len(calls) == 1
    assert delays == []
    assert result.passed is False


def test_redirect_not_followed(case, monkeypatch):
    calls = []
    delays = []

    monkeypatch.setattr(runner, "sleep", delays.append)

    def handler(request):
        calls.append(request)

        return httpx.Response(
            307,
            headers={
                "Location": "https://untrusted.example"
            },
        )

    with httpx.Client(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    ) as client:
        result = runner.evaluate_case(
            client, case, ENDPOINT
        )

    assert len(calls) == 1
    assert delays == []
    assert result.passed is False
