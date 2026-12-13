from time import perf_counter

import httpx
from google import genai
from google.genai import errors, types
from pydantic import ValidationError

from backend.agents.state import AgentState
from backend.core.config import settings
from backend.models.agent import (
    AgentExecutionStep,
    AgentIntent,
    IntentClassification,
)
from backend.prompts.agent_prompts import (
    INTENT_CLASSIFIER_PROMPT,
)


def classify_intent(
    message: str,
) -> tuple[IntentClassification, int]:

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
                system_instruction=INTENT_CLASSIFIER_PROMPT,
                temperature=0.0,
                response_mime_type="application/json",
                response_schema=IntentClassification,
            ),
        )

    if not response.text:
        raise RuntimeError("Empty classification response")

    classification = (
        IntentClassification.model_validate_json(
            response.text
        )
    )

    usage = response.usage_metadata

    total_tokens = (
        usage.total_token_count or 0
        if usage
        else 0
    )

    return classification, total_tokens


def intent_classifier(state: AgentState) -> AgentState:
    start_time = perf_counter()

    safety = state.get("safety")

    if safety is None or not safety.is_safe:
        return {
            "requires_human": True,
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="Intent Classifier",
                    status="skipped",
                ),
            ],
        }

    status = "completed"
    tokens = 0
    error = None

    try:
        classification, tokens = classify_intent(
            state["message"]
        )

        if classification.confidence < 0.65:
            classification = IntentClassification(
                intent=AgentIntent.HUMAN_ESCALATION,
                confidence=classification.confidence,
                reasoning="Classification confidence is low.",
            )
            status = "fallback"

    except (
        errors.APIError,
        httpx.RequestError,
        TimeoutError,
        ValidationError,
        RuntimeError,
    ):
        classification = IntentClassification(
            intent=AgentIntent.HUMAN_ESCALATION,
            confidence=0.0,
            reasoning="Intent classification unavailable.",
        )
        status = "fallback"
        error = "Intent classification failed."

    latency_ms = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    step = AgentExecutionStep(
        agent_name="Intent Classifier",
        status=status,
        latency_ms=latency_ms,
    )

    return {
        "classification": classification,
        "requires_human": (
            classification.intent
            == AgentIntent.HUMAN_ESCALATION
        ),
        "total_tokens": (
            state.get("total_tokens", 0) + tokens
        ),
        "execution_steps": [
            *state.get("execution_steps", []),
            step,
        ],
        "error": error,
    }
