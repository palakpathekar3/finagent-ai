from time import perf_counter

from backend.agents.state import AgentState
from backend.models.agent import AgentExecutionStep, AgentIntent


def general_agent(state: AgentState) -> AgentState:
    start_time = perf_counter()

    safety = state.get("safety")
    classification = state.get("classification")

    allowed = (
        safety is not None
        and safety.is_safe
        and classification is not None
        and classification.intent == AgentIntent.GENERAL_QUERY
        and not state.get("requires_human", False)
    )

    answer = (
        "Hello! I am FinAgent AI, your financial "
        "information assistant. I can help with loan "
        "information, EMI concepts, required documents, "
        "customer enquiries, and lead preparation."
    )

    if not allowed:
        answer = "This request requires manual review."

    return {
        "answer": answer,
        "sources": [],
        "requires_confirmation": False,
        "requires_human": not allowed,
        "execution_steps": [
            *state.get("execution_steps", []),
            AgentExecutionStep(
                agent_name="General Query Agent",
                status="completed" if allowed else "skipped",
                latency_ms=round(
                    (perf_counter() - start_time) * 1000,
                    2,
                ),
            ),
        ],
    }
