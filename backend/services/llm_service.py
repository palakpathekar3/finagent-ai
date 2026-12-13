from time import perf_counter
from uuid import uuid4

from google.genai import types

from backend.core.config import settings
from backend.models.assistant import (
    AssistantRequest,
    AssistantResponse,
)
from backend.prompts.financial_assistant import (
    FINANCIAL_ASSISTANT_SYSTEM_PROMPT,
)
from backend.reliability.gemini_gateway import generate_content


class LLMService:
    def generate_response(
        self,
        request: AssistantRequest,
    ) -> AssistantResponse:

        if settings.llm_provider != "gemini":
            raise RuntimeError("Unsupported LLM provider")

        if not settings.gemini_api_key:
            raise RuntimeError("Gemini API key is missing")

        start_time = perf_counter()

        response = generate_content(
            model=settings.llm_model,
            contents=request.message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    FINANCIAL_ASSISTANT_SYSTEM_PROMPT
                ),
                temperature=settings.llm_temperature,
                max_output_tokens=(
                    settings.llm_max_output_tokens
                ),
            ),
        )

        latency_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

        answer = response.text

        if not answer or not answer.strip():
            raise RuntimeError(
                "LLM returned an empty response"
            )

        usage = response.usage_metadata

        return AssistantResponse(
            session_id=request.session_id or uuid4(),
            answer=answer.strip(),
            model=settings.llm_model,
            provider=settings.llm_provider,
            input_tokens=(
                usage.prompt_token_count or 0
                if usage else 0
            ),
            output_tokens=(
                usage.candidates_token_count or 0
                if usage else 0
            ),
            total_tokens=(
                usage.total_token_count or 0
                if usage else 0
            ),
            latency_ms=latency_ms,
        )


llm_service = LLMService()
