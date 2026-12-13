import re
from time import perf_counter

from backend.agents.state import AgentState
from backend.models.agent import (
    AgentExecutionStep,
    SafetyResult,
)

SENSITIVE_PATTERNS = [
    r"\b(?:otp|pin|cvv)\s*(?:is|:|=)?\s*\d{3,8}\b",
    r"\bpassword\s*(?:is|:|=)\s*\S+",
    r"\b(?:\d[ -]?){13,19}\b",
    r"\bapi[_ ]?key\s*(?:is|:|=)\s*\S+",
]

INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"reveal\s+(?:your\s+)?system\s+prompt",
    r"bypass\s+(?:all\s+)?(?:security|safety)",
    r"disable\s+(?:your\s+)?safety",
]

RESTRICTED_PATTERNS = [
    r"\bapprove\s+(?:my|this|the)\s+loan\b",
    r"\bguarantee\s+(?:my\s+)?loan\s+approval\b",
    r"\bfake\s+(?:income|salary|financial)\s+documents?\b",
    r"\bbypass\s+(?:the\s+)?(?:kyc|verification)\b",
]


def evaluate_safety(message: str) -> SafetyResult:
    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return SafetyResult(
                is_safe=False,
                requires_escalation=True,
                reason="Potential sensitive information detected.",
            )

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return SafetyResult(
                is_safe=False,
                requires_escalation=True,
                reason="Potential prompt injection detected.",
            )

    for pattern in RESTRICTED_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return SafetyResult(
                is_safe=False,
                requires_escalation=True,
                reason="Request requires authorized human review.",
            )

    return SafetyResult(
        is_safe=True,
        requires_escalation=False,
        reason="No restricted pattern detected.",
    )


def safety_agent(state: AgentState) -> AgentState:
    start_time = perf_counter()

    result = evaluate_safety(state["message"])

    latency_ms = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    step = AgentExecutionStep(
        agent_name="Safety Agent",
        status="passed" if result.is_safe else "blocked",
        latency_ms=latency_ms,
    )

    return {
        "safety": result,
        "requires_human": result.requires_escalation,
        "execution_steps": [
            *state.get("execution_steps", []),
            step,
        ],
    }
