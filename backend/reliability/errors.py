import httpx
from google.genai import errors


def classify_provider_error(exc: Exception) -> str:
    if isinstance(exc, errors.APIError):
        code = exc.code

        categories = {
            400: "invalid_request",
            401: "authentication_error",
            403: "permission_denied",
            404: "model_not_found",
            408: "timeout",
            429: "rate_limit_or_quota",
            500: "provider_internal_error",
            502: "provider_bad_gateway",
            503: "provider_unavailable",
            504: "provider_timeout",
        }

        return categories.get(code, "provider_error")

    if isinstance(exc, (TimeoutError, httpx.TimeoutException)):
        return "timeout"

    if isinstance(exc, httpx.RequestError):
        return "network_error"

    return "internal_error"


def is_retryable(exc: Exception) -> bool:
    if isinstance(exc, errors.APIError):
        return exc.code in {
            408, 429, 500, 502, 503, 504
        }

    return isinstance(
        exc,
        (TimeoutError, httpx.TransportError),
    )
