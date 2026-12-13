from time import perf_counter

import httpx
from google.genai import errors
from pydantic import ValidationError

from backend.agents.state import AgentState
from backend.models.agent import AgentExecutionStep, AgentIntent
from backend.models.assistant import AssistantRequest
from backend.rag.pipeline import rag_pipeline


def rag_agent(state: AgentState) -> AgentState:
    start_time = perf_counter()

    safety = state.get("safety")
    classification = state.get("classification")

    if (
        safety is None
        or not safety.is_safe
        or classification is None
        or classification.intent != AgentIntent.FINANCIAL_QUERY
        or state.get("requires_human", False)
    ):
        return {
            "requires_human": True,
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="RAG Agent",
                    status="skipped",
                ),
            ],
        }

    try:
        request = AssistantRequest(
            message=state["message"],
        )

        response = rag_pipeline.generate_response(
            request
        )

        latency_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

        return {
            "answer": response.answer,
            "sources": response.sources,
            "total_tokens": (
                state.get("total_tokens", 0)
                + response.total_tokens
            ),
            "requires_confirmation": False,
            "requires_human": not bool(response.sources),
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="RAG Agent",
                    status="completed",
                    latency_ms=latency_ms,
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
        OSError,
    ):
        latency_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

        return {
            "answer": (
                "I am unable to retrieve reliable financial "
                "information at the moment. Please contact "
                "an authorized financial representative."
            ),
            "sources": [],
            "requires_human": True,
            "requires_confirmation": False,
            "execution_steps": [
                *state.get("execution_steps", []),
                AgentExecutionStep(
                    agent_name="RAG Agent",
                    status="fallback",
                    latency_ms=latency_ms,
                ),
            ],
            "error": "Financial retrieval failed.",
        }
