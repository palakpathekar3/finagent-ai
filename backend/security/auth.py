from secrets import compare_digest
from typing import Annotated

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from backend.core.config import get_settings

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
)


def require_api_key(
    api_key: Annotated[
        str | None,
        Security(api_key_header),
    ],
) -> None:
    settings = get_settings()
    configured_key = settings.internal_api_key

    if configured_key is None:
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable.",
        )

    expected_key = configured_key.get_secret_value()

    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable.",
        )

    if not api_key or not compare_digest(
        api_key.encode("utf-8"),
        expected_key.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API credentials.",
        )
