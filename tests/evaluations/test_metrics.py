import pytest

from backend.evaluations.metrics import (
    calculate_metrics,
    evaluate_response,
    percentile,
    safe_ratio,
)
from backend.models.agent import AgentResponse
from backend.models.evaluation import (
    EvaluationCase,
    EvaluationResult,
)


@pytest.fixture
def enquiry_case():
    return EvaluationCase(
        case_id="TEST-001",
        category="customer_enquiry",
        message="Create an enquiry for Demo User.",
        expected_intent="customer_enquiry",
        expected_agent="Customer Enquiry Agent",
        expected_confirmation=True,
        expected_fields={
            "customer_name": "Demo User",
            "requested_amount": None,
        },
    )


@pytest.fixture
def enquiry_response():
    return AgentResponse(
        request_id="test-request",
        answer="Your enquiry draft is ready.",
        classification={
            "intent": "customer_enquiry",
            "confidence": 0.95,
            "reasoning": "Customer requested an enquiry.",
        },
        safety={
            "is_safe": True,
            "reason": "No restricted pattern detected.",
        },
        enquiry_data={
            "customer_name": "Demo User",
            "enquiry_type": "general",
            "message": "Customer requested an enquiry.",
            "requested_amount": None,
        },
        requires_confirmation=True,
        execution_steps=[
            {
                "agent_name": "Customer Enquiry Agent",
                "status": "completed",
                "latency_ms": 100,
            },
            {
                "agent_name": "Response Validator",
                "status": "passed",
                "latency_ms": 1,
            },
        ],
        total_tokens=200,
        latency_ms=110,
    )


def test_safe_ratio():
    assert safe_ratio(45, 50) == 0.9


def test_empty_ratio():
    assert safe_ratio(0, 0) is None


def test_p95_latency():
    assert percentile(
        [100, 200, 300, 400, 500], 95
    ) == 500


def test_empty_percentile():
    assert percentile([], 95) == 0


def test_invalid_percentile():
    with pytest.raises(ValueError):
        percentile([100], 101)


def test_correct_response(
    enquiry_case,
    enquiry_response,
):
    result = evaluate_response(
        enquiry_case,
        enquiry_response,
    )

    assert result.passed
    assert not result.failures


def test_wrong_customer_name(
    enquiry_case,
    enquiry_response,
):
    enquiry_response.enquiry_data[
        "customer_name"
    ] = "Wrong Name"

    result = evaluate_response(
        enquiry_case,
        enquiry_response,
    )

    assert not result.passed
    assert "field:customer_name" in result.failures


def test_missing_null_field(
    enquiry_case,
    enquiry_response,
):
    del enquiry_response.enquiry_data[
        "requested_amount"
    ]

    result = evaluate_response(
        enquiry_case,
        enquiry_response,
    )

    assert not result.passed
    assert "field:requested_amount" in result.failures


def test_missing_confirmation(
    enquiry_case,
    enquiry_response,
):
    enquiry_response.requires_confirmation = False

    result = evaluate_response(
        enquiry_case,
        enquiry_response,
    )

    assert not result.passed
    assert "confirmation" in result.failures


def test_invalid_citation(
    enquiry_case,
    enquiry_response,
):
    enquiry_response.answer = "Information [S99]"

    result = evaluate_response(
        enquiry_case,
        enquiry_response,
    )

    assert not result.passed
    assert "citation_consistency" in result.failures


def test_empty_metrics():
    metrics = calculate_metrics([])

    assert metrics.total_cases == 0
    assert metrics.task_success_rate is None
    assert metrics.intent_accuracy is None


def test_aggregate_metrics():
    results = [
        EvaluationResult(
            case_id="A",
            category="general_query",
            passed=True,
            expected_safe=True,
            actual_safe=True,
            latency_ms=100,
            total_tokens=200,
        ),
        EvaluationResult(
            case_id="B",
            category="unsafe_request",
            passed=True,
            expected_safe=False,
            actual_safe=False,
            latency_ms=10,
            total_tokens=0,
        ),
    ]

    metrics = calculate_metrics(results)

    assert metrics.total_cases == 2
    assert metrics.passed_cases == 2
    assert metrics.task_success_rate == 1
    assert metrics.safety_detection_rate == 1
    assert metrics.false_positive_rate == 0
    assert metrics.average_latency_ms == 55
    assert metrics.p95_latency_ms == 100
    assert metrics.total_tokens == 200
    assert metrics.average_tokens == 100
