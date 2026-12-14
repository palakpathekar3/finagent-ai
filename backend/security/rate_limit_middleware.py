from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from backend.security.api_rate_limiter import SlidingWindowRateLimiter


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        chat_limit: int = 10,
        general_limit: int = 60,
    ):
        super().__init__(app)

        self.chat_limiter = SlidingWindowRateLimiter(chat_limit)
        self.general_limiter = SlidingWindowRateLimiter(general_limit)

    async def dispatch(self, request: Request, call_next):
        path = request.url.path.rstrip("/")

        if (
            request.method == "OPTIONS"
            or not path.startswith("/api/v1/")
        ):
            return await call_next(request)

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        limiter = (
            self.chat_limiter
            if path == "/api/v1/agents/chat"
            else self.general_limiter
        )

        allowed, retry_after = limiter.check(client_ip)

        if not allowed:
            return JSONResponse(
                status_code=429,
                headers={
                    "Retry-After": str(retry_after),
                    "Cache-Control": "no-store",
                },
                content={
                    "success": False,
                    "message": "Too many requests. Please try again later.",
                    "data": None,
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": "Request limit exceeded.",
                        "field": None,
                    },
                },
            )

        return await call_next(request)
