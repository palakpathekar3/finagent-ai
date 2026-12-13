from google import genai
from google.genai import types

from backend.core.config import settings
from backend.reliability.retry import execute_with_retry


def create_gemini_client() -> genai.Client:
    if not settings.gemini_api_key:
        raise RuntimeError("Gemini API key is missing")

    return genai.Client(
        api_key=settings.gemini_api_key.get_secret_value(),
        http_options=types.HttpOptions(
            timeout=settings.llm_timeout_seconds * 1000,
            retry_options=types.HttpRetryOptions(
                attempts=1,
            ),
        ),
    )


def generate_content(
    *,
    model: str,
    contents,
    config,
):
    def operation():
        with create_gemini_client() as client:
            return client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )

    return execute_with_retry(
        operation,
        max_attempts=2,
    )


def embed_content(
    *,
    model: str,
    contents,
    config,
):
    def operation():
        with create_gemini_client() as client:
            return client.models.embed_content(
                model=model,
                contents=contents,
                config=config,
            )

    return execute_with_retry(
        operation,
        max_attempts=2,
    )
