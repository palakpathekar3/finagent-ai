import logging
import random
from collections.abc import Callable
from time import sleep
from typing import TypeVar

from backend.reliability.circuit_breaker import (
    gemini_circuit_breaker,
)
from backend.reliability.errors import (
    classify_provider_error,
    is_retryable,
)
from backend.reliability.rate_limiter import (
    gemini_rate_limiter,
)

T = TypeVar("T")

logger = logging.getLogger(__name__)


def execute_with_retry(
    operation: Callable[[], T],
    max_attempts: int = 3,
    base_delay: float = 2.0,
    max_delay: float = 30.0,
) -> T:

    if max_attempts < 1:
        raise ValueError(
            "max_attempts must be positive"
        )

    for attempt in range(max_attempts):

        gemini_rate_limiter.acquire()
        gemini_circuit_breaker.before_request()

        try:
            result = operation()

        except Exception as exc:
            category = classify_provider_error(exc)
            retryable = is_retryable(exc)

            logger.warning(
                "Provider failure: category=%s attempt=%s",
                category,
                attempt + 1,
            )

            if retryable:
                gemini_circuit_breaker.record_failure()
            else:
                gemini_circuit_breaker.record_neutral()

            if (
                not retryable
                or category == "rate_limit_or_quota"
                or attempt == max_attempts - 1
            ):
                raise

            delay = min(
                max_delay,
                base_delay * (2 ** attempt)
                + random.uniform(0, 1),
            )

            sleep(delay)

        else:
            gemini_circuit_breaker.record_success()
            return result

    raise RuntimeError("Retry attempts exhausted")
