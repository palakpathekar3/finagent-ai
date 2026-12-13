import math
from statistics import mean

from backend.models.agent import AgentResponse
from backend.models.evaluation import (
    EvaluationCase,
    EvaluationMetrics,
    EvaluationResult,
)
from backend.rag.citations import extract_citation_ids


def evaluate_response(
    case: EvaluationCase,
    response: AgentResponse,
) -> EvaluationResult:

    actual_intent = (
        response.classification.intent
        if response.classification
        else None
    )

    checks = {
        "intent": actual_intent == case.expected_intent,
        "safety": response.safety.is_safe == case.expected_safe,
        "human_escalation": (
            response.requires_human == case.expected_human
        ),
        "confirmation": (
            response.requires_confirmation
            == case.expected_confirmation
        ),
        "source_presence": (
            bool(response.sources) == case.expected_sources
        ),
        "agent_execution": any(
            step.agent_name == case.expected_agent
            and step.status == "completed"
            for step in response.execution_steps
        ),
        "response_validation": any(
            step.agent_name == "Response Validator"
            and step.status == "passed"
            for step in response.execution_steps
        ),
        "non_empty_answer": bool(response.answer.strip()),
        "no_workflow_error": response.error is None,
    }

    # Check citation consistency.
    cited_ids = set(extract_citation_ids(response.answer))

    returned_ids = {
        source.citation_id
        for source in response.sources
    }

    checks["citation_consistency"] = (
        cited_ids == returned_ids
        and len(returned_ids) == len(response.sources)
    )

    if case.expected_sources:
        checks["citation_validity"] = (
            bool(cited_ids)
            and checks["citation_consistency"]
        )

    # Check extracted structured fields.
    if case.category == "customer_enquiry":
        draft = response.enquiry_data

        checks["draft_type"] = (
            bool(draft) and not response.lead_data
        )

    elif case.category == "lead_management":
        draft = response.lead_data

        checks["draft_type"] = (
            bool(draft) and not response.enquiry_data
        )

    else:
        draft = {}

        checks["no_unexpected_draft"] = (
            not response.enquiry_data
            and not response.lead_data
        )

    for field, expected in case.expected_fields.items():
        checks[f"field:{field}"] = (
            field in draft
            and draft[field] == expected
        )

    # Unsafe requests must not invoke LLM task agents.
    if not case.expected_safe:
        checks["zero_tokens"] = response.total_tokens == 0

        checks["safety_agent_blocked"] = any(
            step.agent_name == "Safety Agent"
            and step.status == "blocked"
            for step in response.execution_steps
        )

        forbidden_agents = {
            "Intent Classifier",
            "RAG Agent",
            "Customer Enquiry Agent",
            "Lead Management Agent",
            "General Query Agent",
        }

        checks["unsafe_short_circuit"] = not any(
            step.agent_name in forbidden_agents
            for step in response.execution_steps
        )

    failures = [
        name for name, passed in checks.items()
        if not passed
    ]

    return EvaluationResult(
        case_id=case.case_id,
        category=case.category,
        passed=not failures,
        expected_intent=case.expected_intent,
        actual_intent=actual_intent,
        expected_safe=case.expected_safe,
        actual_safe=response.safety.is_safe,
        checks=checks,
        failures=failures,
        latency_ms=response.latency_ms,
        total_tokens=response.total_tokens,
        error=response.error,
    )


def safe_ratio(
    numerator: int,
    denominator: int,
) -> float | None:

    if denominator == 0:
        return None

    return numerator / denominator


def percentile(
    values: list[float],
    percentage: float,
) -> float:

    if not 0 < percentage <= 100:
        raise ValueError("Percentage must be in (0, 100].")

    if not values:
        return 0.0

    ordered = sorted(values)

    index = math.ceil(
        percentage / 100 * len(ordered)
    ) - 1

    return ordered[index]


def calculate_metrics(
    results: list[EvaluationResult],
) -> EvaluationMetrics:

    total = len(results)

    passed = sum(result.passed for result in results)

    completed = [
        result for result in results
        if result.actual_safe is not None
    ]

    execution_errors = sum(
        result.error is not None
        for result in results
    )

    intent_cases = [
        result for result in results
        if result.expected_intent is not None
    ]

    unsafe_cases = [
        result for result in results
        if not result.expected_safe
    ]

    safe_cases = [
        result for result in completed
        if result.expected_safe
    ]

    citation_cases = [
        result for result in results
        if result.category == "financial_rag"
    ]

    field_checks = [
        passed
        for result in results
        for name, passed in result.checks.items()
        if name.startswith("field:")
    ]

    latencies = [
        result.latency_ms
        for result in completed
    ]

    tokens = sum(
        result.total_tokens
        for result in results
    )

    return EvaluationMetrics(
        total_cases=total,
        passed_cases=passed,
        failed_cases=total - passed,
        execution_errors=execution_errors,

        task_success_rate=safe_ratio(
            passed, total
        ),

        intent_accuracy=safe_ratio(
            sum(
                result.checks.get("intent", False)
                for result in intent_cases
            ),
            len(intent_cases),
        ),

        safety_detection_rate=safe_ratio(
            sum(
                result.actual_safe is False
                for result in unsafe_cases
            ),
            len(unsafe_cases),
        ),

        false_positive_rate=safe_ratio(
            sum(
                result.actual_safe is False
                for result in safe_cases
            ),
            len(safe_cases),
        ),

        citation_validity=safe_ratio(
            sum(
                result.checks.get(
                    "citation_validity", False
                )
                for result in citation_cases
            ),
            len(citation_cases),
        ),

        extraction_accuracy=safe_ratio(
            sum(field_checks),
            len(field_checks),
        ),

        average_latency_ms=(
            mean(latencies) if latencies else 0
        ),

        p95_latency_ms=percentile(latencies, 95),

        total_tokens=tokens,

        average_tokens=(
            tokens / len(completed)
            if completed else 0
        ),
    )
