import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)

ERRORS = {
    400: ("BAD_REQUEST", "Invalid request."),
    401: ("UNAUTHORIZED", "Authentication required."),
    403: ("FORBIDDEN", "Access denied."),
    404: ("NOT_FOUND", "Resource not found."),
    409: ("CONFLICT", "Resource conflict."),
    410: ("ENDPOINT_RETIRED", "Endpoint is retired."),
    422: ("VALIDATION_ERROR", "Request validation failed."),
    429: ("RATE_LIMIT_EXCEEDED", "Too many requests."),
    500: ("INTERNAL_SERVER_ERROR", "Internal server error."),
    503: ("SERVICE_UNAVAILABLE", "Service unavailable."),
}


def error_response(
    status_code: int,
    code: str,
    message: str,
    headers: dict | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        headers={
            **(headers or {}),
            "Cache-Control": "no-store",
        },
        content={
            "success": False,
            "message": message,
            "data": None,
            "error": {
                "code": code,
                "message": message,
                "field": None,
            },
        },
    )


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException,
    ):
        code, message = ERRORS.get(
            exc.status_code,
            ("HTTP_ERROR", "Request could not be processed."),
        )

        safe_headers = {
            name: value
            for name, value in (exc.headers or {}).items()
            if name.lower() in {
                "retry-after",
                "www-authenticate",
                "allow",
            }
        }

        return error_response(
            exc.status_code,
            code,
            message,
            safe_headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        return error_response(
            422,
            "VALIDATION_ERROR",
            "Request validation failed.",
        )

    @app.exception_handler(Exception)
    async def internal_exception_handler(
        request: Request,
        exc: Exception,
    ):
        logger.error(
            "Unhandled application error: %s",
            type(exc).__name__,
        )

        return error_response(
            500,
            "INTERNAL_SERVER_ERROR",
            "An unexpected error occurred.",
        )
