from threading import Lock
from time import monotonic


class CircuitOpenError(RuntimeError):
    pass


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 60.0,
    ):
        if failure_threshold < 1:
            raise ValueError("Invalid failure threshold")

        if recovery_timeout <= 0:
            raise ValueError("Invalid recovery timeout")

        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.opened_at = 0.0
        self.state = "closed"
        self.lock = Lock()

    def before_request(self) -> None:
        with self.lock:
            if self.state == "closed":
                return

            if self.state == "half_open":
                raise CircuitOpenError(
                    "Provider recovery probe in progress"
                )

            elapsed = monotonic() - self.opened_at

            if elapsed < self.recovery_timeout:
                raise CircuitOpenError(
                    "Provider temporarily unavailable"
                )

            self.state = "half_open"

    def record_success(self) -> None:
        with self.lock:
            self.failure_count = 0
            self.state = "closed"

    def record_failure(self) -> None:
        with self.lock:
            self.failure_count += 1

            if (
                self.state == "half_open"
                or self.failure_count >= self.failure_threshold
            ):
                self.state = "open"
                self.opened_at = monotonic()

    def record_neutral(self) -> None:
        with self.lock:
            if self.state == "half_open":
                self.state = "open"
                self.opened_at = monotonic()

    def get_status(self) -> dict:
        with self.lock:
            return {
                "state": self.state,
                "failure_count": self.failure_count,
                "failure_threshold": self.failure_threshold,
                "recovery_timeout": self.recovery_timeout,
            }


gemini_circuit_breaker = CircuitBreaker(
    failure_threshold=3,
    recovery_timeout=60.0,
)
