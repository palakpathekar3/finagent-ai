from collections import deque
from math import ceil
from threading import Lock
from time import monotonic


class SlidingWindowRateLimiter:
    def __init__(
        self,
        limit: int,
        window_seconds: float = 60.0,
        max_clients: int = 10000,
    ):
        if limit <= 0 or window_seconds <= 0 or max_clients <= 0:
            raise ValueError("Rate limit settings must be positive.")

        self.limit = limit
        self.window_seconds = window_seconds
        self.max_clients = max_clients
        self.requests: dict[str, deque[float]] = {}
        self.lock = Lock()

    def check(self, client: str) -> tuple[bool, int]:
        with self.lock:
            now = monotonic()
            cutoff = now - self.window_seconds

            if client not in self.requests:
                if len(self.requests) >= self.max_clients:
                    expired = [
                        key
                        for key, timestamps in self.requests.items()
                        if not timestamps or timestamps[-1] <= cutoff
                    ]

                    for key in expired:
                        del self.requests[key]

                if len(self.requests) >= self.max_clients:
                    return False, ceil(self.window_seconds)

                self.requests[client] = deque()

            timestamps = self.requests[client]

            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= self.limit:
                retry_after = ceil(
                    timestamps[0] + self.window_seconds - now
                )
                return False, max(1, retry_after)

            timestamps.append(now)
            return True, 0
