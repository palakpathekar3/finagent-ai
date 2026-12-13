from time import perf_counter

from backend.agents.state import AgentState
from backend.models.agent import AgentExecutionStep


def escalation_agent(state: AgentState) -> AgentState:
    start_time = perf_counter()

    safety = state.get("safety")

    if safety is None or not safety.is_safe:
        answer = (
            "This request cannot be processed safely. "
            "Please avoid sharing passwords, OTPs, "
            "or sensitive financial information. "
            "Contact an authorized representative."
        )

    elif state.get("error"):
        answer = (
            "The automated service could not complete "
            "your request. Please contact an authorized "
            "financial representative for assistance."
        )

    else:
        answer = (
            "Your request requires human assistance. "
            "Please contact an authorized financial "
            "representative. No support ticket has "
            "been created automatically."
        )

    return {
        "answer": answer,
        "requires_human": True,
        "requires_confirmation": False,
        "sources": [],
        "enquiry_data": {},
        "lead_data": {},
        "execution_steps": [
            *state.get("execution_steps", []),
            AgentExecutionStep(
                agent_name="Human Escalation Agent",
                status="completed",
                latency_ms=round(
                    (perf_counter() - start_time) * 1000,
                    2,
                ),
            ),
        ],
    }
