from typing import TypedDict

from backend.models.agent import (
    AgentExecutionStep,
    IntentClassification,
    SafetyResult,
)
from backend.models.assistant import SourceCitation


class AgentState(TypedDict, total=False):
    request_id: str
    message: str

    classification: IntentClassification
    safety: SafetyResult

    answer: str
    sources: list[SourceCitation]

    enquiry_data: dict
    lead_data: dict

    requires_confirmation: bool
    requires_human: bool

    execution_steps: list[AgentExecutionStep]

    total_tokens: int
    latency_ms: float

    error: str | None
