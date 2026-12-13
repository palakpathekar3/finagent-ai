from threading import Lock
from time import monotonic, sleep


class RateLimiter:
    def __init__(self, requests_per_minute: int = 6):
        if requests_per_minute < 1:
            raise ValueError(
                "Requests per minute must be positive"
            )

        self.interval = 60 / requests_per_minute
        self.next_request = 0.0
        self.lock = Lock()

    def acquire(self) -> None:
        with self.lock:
            now = monotonic()

            scheduled = max(
                now,
                self.next_request,
            )

            self.next_request = (
                scheduled + self.interval
            )

            delay = scheduled - now

        if delay > 0:
            sleep(delay)


gemini_rate_limiter = RateLimiter(
    requests_per_minute=6
)
