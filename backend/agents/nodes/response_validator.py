from time import perf_counter

from pydantic import ValidationError

from backend.agents.nodes.safety_agent import evaluate_safety
from backend.agents.state import AgentState
from backend.models.agent import (
    AgentExecutionStep,
    AgentIntent,
    EnquiryDraft,
    LeadDraft,
)
from backend.rag.citations import extract_citation_ids
from backend.security.content_scanner import contains_restricted_content


def response_validator(state: AgentState) -> AgentState:
    start_time = perf_counter()

    answer = state.get("answer", "").strip()
    sources = state.get("sources", [])
    classification = state.get("classification")
    safety = state.get("safety")
    enquiry = state.get("enquiry_data", {})
    lead = state.get("lead_data", {})

    issues = []

    if not answer:
        issues.append("Empty response")

    output_safety = evaluate_safety(answer)

    if not output_safety.is_safe:
        issues.append(
            "Potentially restricted response: "
            + output_safety.reason
        )

    cited_ids = set(extract_citation_ids(answer))
    available_ids = {
        source.citation_id for source in sources
    }

    if cited_ids != available_ids:
        issues.append("Citation mismatch")

    if (safety is None or not safety.is_safe) and not state.get("requires_human"):
        issues.append("Missing safety escalation")

    if (
        classification is not None
        and classification.intent == AgentIntent.FINANCIAL_QUERY
        and not state.get("requires_human")
        and not sources
    ):
        issues.append("Missing financial citations")

    if contains_restricted_content(enquiry):
        issues.append("Restricted content in enquiry draft")

    if contains_restricted_content(lead):
        issues.append("Restricted content in lead draft")

    if (
        classification is not None
        and contains_restricted_content(classification.reasoning)
    ):
        issues.append("Restricted classification content")

    if enquiry and lead:
        issues.append("Conflicting drafts")

    try:
        if enquiry:
            EnquiryDraft.model_validate(enquiry)

        if lead:
            LeadDraft.model_validate(lead)

    except ValidationError:
        issues.append("Invalid draft")

    if (enquiry or lead) and not state.get("requires_confirmation"):
        issues.append("Missing confirmation requirement")

    if state.get("requires_confirmation") and not (enquiry or lead):
        issues.append("Missing confirmation draft")

    if state.get("requires_human") and state.get("requires_confirmation"):
        issues.append("Conflicting review flags")

    step = AgentExecutionStep(
        agent_name="Response Validator",
        status="blocked" if issues else "passed",
        latency_ms=round(
            (perf_counter() - start_time) * 1000,
            2,
        ),
    )

    result = {
        "execution_steps": [
            *state.get("execution_steps", []),
            step,
        ],
    }

    if issues:
        result.update({
            "answer": (
                "The generated response could not be "
                "validated. Please contact an authorized "
                "representative."
            ),
            "classification": None,
            "sources": [],
            "enquiry_data": {},
            "lead_data": {},
            "requires_human": True,
            "requires_confirmation": False,
            "error": "; ".join(issues),
        })

    return result
