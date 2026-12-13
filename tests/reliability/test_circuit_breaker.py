import pytest

from backend.reliability.circuit_breaker import (
    CircuitBreaker,
    CircuitOpenError,
)


def test_initial_state():
    breaker = CircuitBreaker()

    assert breaker.get_status()["state"] == "closed"


def test_closed_allows_requests():
    breaker = CircuitBreaker()
    breaker.before_request()


def test_failure_threshold():
    breaker = CircuitBreaker(failure_threshold=3)

    breaker.record_failure()
    breaker.record_failure()

    assert breaker.get_status()["state"] == "closed"

    breaker.record_failure()

    assert breaker.get_status()["state"] == "open"


def test_open_blocks_requests():
    breaker = CircuitBreaker(failure_threshold=1)
    breaker.record_failure()

    with pytest.raises(CircuitOpenError):
        breaker.before_request()


def test_success_resets_failures():
    breaker = CircuitBreaker()

    breaker.record_failure()
    breaker.record_success()

    assert breaker.get_status()["failure_count"] == 0


def test_half_open_recovery(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "backend.reliability.circuit_breaker.monotonic",
        lambda: clock[0],
    )

    breaker = CircuitBreaker(
        failure_threshold=1,
        recovery_timeout=60,
    )

    breaker.record_failure()
    clock[0] = 161.0

    breaker.before_request()

    assert breaker.get_status()["state"] == "half_open"

    breaker.record_success()

    assert breaker.get_status()["state"] == "closed"


def test_half_open_failure(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "backend.reliability.circuit_breaker.monotonic",
        lambda: clock[0],
    )

    breaker = CircuitBreaker(
        failure_threshold=1,
        recovery_timeout=60,
    )

    breaker.record_failure()
    clock[0] = 161.0

    breaker.before_request()
    breaker.record_failure()

    assert breaker.get_status()["state"] == "open"


def test_only_one_recovery_probe(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "backend.reliability.circuit_breaker.monotonic",
        lambda: clock[0],
    )

    breaker = CircuitBreaker(failure_threshold=1)

    breaker.record_failure()
    clock[0] = 161.0

    breaker.before_request()

    with pytest.raises(CircuitOpenError):
        breaker.before_request()


def test_invalid_threshold():
    with pytest.raises(ValueError):
        CircuitBreaker(failure_threshold=0)


def test_invalid_timeout():
    with pytest.raises(ValueError):
        CircuitBreaker(recovery_timeout=0)


def test_neutral_failure_during_recovery(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "backend.reliability.circuit_breaker.monotonic",
        lambda: clock[0],
    )

    breaker = CircuitBreaker(failure_threshold=1)

    breaker.record_failure()
    clock[0] = 161.0

    breaker.before_request()
    breaker.record_neutral()

    assert breaker.get_status()["state"] == "open"
