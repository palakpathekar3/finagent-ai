import pytest

from backend.evaluations.checkpoint import (
    dataset_fingerprint,
    load_checkpoint,
    save_checkpoint,
)
from backend.models.evaluation import (
    EvaluationCase,
    EvaluationResult,
)

ENDPOINT = "http://localhost:8000/api/v1/agents/chat"


@pytest.fixture
def cases():
    return [
        EvaluationCase(
            case_id="TEST-001",
            category="general_query",
            message="Hello assistant",
            expected_agent="General Query Agent",
        )
    ]


def test_fingerprint_deterministic(cases):
    assert (
        dataset_fingerprint(cases)
        == dataset_fingerprint(cases)
    )


def test_fingerprint_changes(cases):
    changed = [
        cases[0].model_copy(
            update={"message": "Good morning"}
        )
    ]

    assert (
        dataset_fingerprint(cases)
        != dataset_fingerprint(changed)
    )


def test_new_checkpoint(cases, tmp_path):
    path = tmp_path / "checkpoint.json"

    checkpoint = load_checkpoint(
        cases,
        ENDPOINT,
        path,
    )

    assert checkpoint.results == {}


def test_checkpoint_roundtrip(cases, tmp_path):
    path = tmp_path / "checkpoint.json"

    checkpoint = load_checkpoint(
        cases,
        ENDPOINT,
        path,
    )

    checkpoint.results["TEST-001"] = EvaluationResult(
        case_id="TEST-001",
        category="general_query",
        passed=True,
        expected_safe=True,
        actual_safe=True,
    )

    save_checkpoint(checkpoint, path)

    restored = load_checkpoint(
        cases,
        ENDPOINT,
        path,
    )

    assert restored == checkpoint


def test_dataset_mismatch(cases, tmp_path):
    path = tmp_path / "checkpoint.json"

    checkpoint = load_checkpoint(
        cases,
        ENDPOINT,
        path,
    )

    save_checkpoint(checkpoint, path)

    changed = [
        cases[0].model_copy(
            update={"message": "Different message"}
        )
    ]

    with pytest.raises(
        ValueError,
        match="dataset mismatch",
    ):
        load_checkpoint(changed, ENDPOINT, path)


def test_endpoint_mismatch(cases, tmp_path):
    path = tmp_path / "checkpoint.json"

    checkpoint = load_checkpoint(
        cases,
        ENDPOINT,
        path,
    )

    save_checkpoint(checkpoint, path)

    with pytest.raises(
        ValueError,
        match="endpoint mismatch",
    ):
        load_checkpoint(
            cases,
            "http://another-server",
            path,
        )


def test_corrupted_checkpoint(cases, tmp_path):
    path = tmp_path / "checkpoint.json"

    path.write_text("invalid json")

    with pytest.raises(ValueError):
        load_checkpoint(cases, ENDPOINT, path)
