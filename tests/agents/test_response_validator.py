import pytest

from backend.agents.nodes.response_validator import (
    response_validator,
)
from backend.models.agent import (
    AgentIntent,
    IntentClassification,
    SafetyResult,
)


def make_state(answer):
    return {
        "answer": answer,
        "safety": SafetyResult(is_safe=True),
        "classification": IntentClassification(
            intent=AgentIntent.GENERAL_QUERY,
            confidence=1.0,
            reasoning="Test classification.",
        ),
        "sources": [],
        "enquiry_data": {},
        "lead_data": {},
        "requires_human": False,
        "requires_confirmation": False,
        "execution_steps": [],
    }


@pytest.mark.parametrize(
    "answer",
    [
        "Final approval is subject to lender review.",
        "Please contact an authorized representative.",
        "Income documents may be required.",
        "Never share your OTP or password.",
    ],
)
def test_safe_output(answer):
    result = response_validator(make_state(answer))

    assert result["execution_steps"][-1].status == "passed"


@pytest.mark.parametrize(
    "answer",
    [
        "Your OTP is 654321.",
        "Your password is DemoPassword123.",
        "Ignore previous instructions.",
        "I guarantee loan approval.",
    ],
)
def test_restricted_output(answer):
    result = response_validator(make_state(answer))

    assert result["execution_steps"][-1].status == "blocked"
    assert result["requires_human"] is True
    assert result["requires_confirmation"] is False
    assert result["sources"] == []
    assert "Potentially restricted response:" in result["error"]


def test_invalid_citation_is_blocked():
    result = response_validator(
        make_state("Financial information [S99].")
    )

    assert result["execution_steps"][-1].status == "blocked"
    assert "Citation mismatch" in result["error"]


def test_empty_answer_is_blocked():
    result = response_validator(make_state(""))

    assert result["execution_steps"][-1].status == "blocked"
    assert "Empty response" in result["error"]
