import pytest

from backend.reliability.rate_limiter import RateLimiter


def test_interval():
    limiter = RateLimiter(
        requests_per_minute=6
    )

    assert limiter.interval == 10


def test_invalid_rate():
    with pytest.raises(ValueError):
        RateLimiter(requests_per_minute=0)


def test_request_spacing(monkeypatch):
    delays = []

    monkeypatch.setattr(
        "backend.reliability.rate_limiter.monotonic",
        lambda: 100.0,
    )

    monkeypatch.setattr(
        "backend.reliability.rate_limiter.sleep",
        delays.append,
    )

    limiter = RateLimiter(
        requests_per_minute=6
    )

    limiter.acquire()
    limiter.acquire()
    limiter.acquire()

    assert delays == [10.0, 20.0]
