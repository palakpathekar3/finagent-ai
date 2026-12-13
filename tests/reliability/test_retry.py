from unittest.mock import Mock

import httpx
import pytest

from backend.reliability.errors import (
    classify_provider_error,
    is_retryable,
)
from backend.reliability.retry import execute_with_retry


@pytest.fixture(autouse=True)
def disable_waiting(monkeypatch):
    from backend.reliability.circuit_breaker import CircuitBreaker

    monkeypatch.setattr(
        "backend.reliability.retry.gemini_circuit_breaker",
        CircuitBreaker(failure_threshold=10),
    )

    monkeypatch.setattr(
        "backend.reliability.retry.sleep",
        lambda _: None,
    )

    monkeypatch.setattr(
        "backend.reliability.retry.gemini_rate_limiter.acquire",
        lambda: None,
    )


def test_timeout_classification():
    assert classify_provider_error(
        TimeoutError()
    ) == "timeout"


def test_network_error_classification():
    assert classify_provider_error(
        httpx.ConnectError("Connection failed")
    ) == "network_error"


def test_internal_error_classification():
    assert classify_provider_error(
        ValueError("Invalid value")
    ) == "internal_error"


def test_retryable_timeout():
    assert is_retryable(TimeoutError())


def test_non_retryable_error():
    assert not is_retryable(ValueError())


def test_successful_operation():
    operation = Mock(return_value="success")

    assert execute_with_retry(operation) == "success"
    assert operation.call_count == 1


def test_retry_then_success():
    operation = Mock(
        side_effect=[
            TimeoutError(),
            "success",
        ]
    )

    assert execute_with_retry(operation) == "success"
    assert operation.call_count == 2


def test_retry_exhaustion():
    operation = Mock(
        side_effect=TimeoutError()
    )

    with pytest.raises(TimeoutError):
        execute_with_retry(operation)

    assert operation.call_count == 3


def test_non_retryable_not_repeated():
    operation = Mock(
        side_effect=ValueError()
    )

    with pytest.raises(ValueError):
        execute_with_retry(operation)

    assert operation.call_count == 1


def test_invalid_attempts():
    with pytest.raises(ValueError):
        execute_with_retry(
            lambda: "success",
            max_attempts=0,
        )
