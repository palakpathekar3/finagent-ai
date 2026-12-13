from time import perf_counter

import httpx
from google.genai import errors
from pydantic import ValidationError

from backend.agents.state import AgentState
from backend.models.agent import (
    AgentExecutionStep,
    AgentIntent,
    LeadDraft,
)
from backend.prompts.agent_prompts import (
    LEAD_EXTRACTION_PROMPT,
)
from backend.services.structured_extraction import (
    extract_structured,
)


def lead_agent(state: AgentState) -> AgentState:
    start_time = perf_counter()

    safety = state.get("safety")
    classification = state.get("classification")

    if (
        safety is None
        or not safety.is_safe
        or classification is None
        or classification.intent != AgentIntent.LEAD_MANAGEMENT
        or state.get("requires_human", False)
    ):
        return {
            "requires_human": True,
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="Lead Management Agent",
                    status="skipped",
                ),
            ],
        }

    try:
        draft, tokens = extract_structured(
            message=state["message"],
            prompt=LEAD_EXTRACTION_PROMPT,
            schema=LeadDraft,
        )

        lead_data = draft.model_dump(mode="json")
        lead_data["source"] = "ai_assistant"

        answer = (
            "A lead draft has been prepared for review. "
            "No lead has been created or updated. "
            "An authorized user must confirm the details."
        )

        if draft.customer_name is None:
            answer += " Please provide the customer name."

        return {
            "lead_data": lead_data,
            "answer": answer,
            "sources": [],
            "requires_confirmation": True,
            "requires_human": False,
            "total_tokens": (
                state.get("total_tokens", 0) + tokens
            ),
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="Lead Management Agent",
                    status="completed",
                    latency_ms=round(
                        (perf_counter() - start_time) * 1000,
                        2,
                    ),
                ),
            ],
            "error": None,
        }

    except (
        errors.APIError,
        httpx.RequestError,
        TimeoutError,
        ValidationError,
        RuntimeError,
    ):
        return {
            "answer": (
                "Unable to prepare the lead draft. "
                "Please request manual review."
            ),
            "requires_confirmation": False,
            "requires_human": True,
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="Lead Management Agent",
                    status="fallback",
                    latency_ms=round(
                        (perf_counter() - start_time) * 1000,
                        2,
                    ),
                ),
            ],
            "error": "Lead extraction failed.",
        }
