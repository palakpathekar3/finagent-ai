from typing import TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel

from backend.core.config import settings

T = TypeVar("T", bound=BaseModel)


def extract_structured(
    message: str,
    prompt: str,
    schema: type[T],
) -> tuple[T, int]:

    if not settings.gemini_api_key:
        raise RuntimeError("Gemini API key is missing")

    with genai.Client(
        api_key=settings.gemini_api_key.get_secret_value(),
        http_options=types.HttpOptions(
            timeout=settings.llm_timeout_seconds * 1000,
        ),
    ) as client:
        response = client.models.generate_content(
            model=settings.llm_model,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=prompt,
                temperature=0.0,
                response_mime_type="application/json",
                response_schema=schema,
            ),
        )

    if not response.text:
        raise RuntimeError("Empty structured response")

    result = schema.model_validate_json(response.text)

    usage = response.usage_metadata

    tokens = (
        usage.total_token_count or 0
        if usage
        else 0
    )

    return result, tokens
