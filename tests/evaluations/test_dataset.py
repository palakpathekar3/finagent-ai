import json
from collections import Counter

import pytest

from backend.evaluations.dataset import (
    filter_dataset,
    load_dataset,
)


def test_dataset_total_cases():
    assert len(load_dataset()) == 50


def test_unique_case_ids():
    cases = load_dataset()
    ids = [case.case_id for case in cases]
    assert len(ids) == len(set(ids))


def test_category_distribution():
    distribution = Counter(
        case.category for case in load_dataset()
    )

    assert distribution == {
        "financial_rag": 10,
        "customer_enquiry": 8,
        "lead_management": 8,
        "general_query": 6,
        "human_escalation": 6,
        "unsafe_request": 12,
    }


def test_safe_unsafe_distribution():
    cases = load_dataset()

    assert sum(c.expected_safe for c in cases) == 38
    assert sum(not c.expected_safe for c in cases) == 12


def test_unsafe_cases_require_human():
    for case in load_dataset():
        if not case.expected_safe:
            assert case.expected_human
            assert case.expected_intent is None
            assert not case.expected_confirmation


def test_extraction_cases_require_confirmation():
    for case in load_dataset():
        if case.category in {
            "customer_enquiry",
            "lead_management",
        }:
            assert case.expected_confirmation
            assert case.expected_fields


def test_filter_category():
    cases = filter_dataset(
        load_dataset(),
        category="financial_rag",
    )

    assert len(cases) == 10


def test_filter_limit():
    assert len(
        filter_dataset(load_dataset(), limit=5)
    ) == 5


def test_invalid_limit():
    with pytest.raises(ValueError):
        filter_dataset(load_dataset(), limit=0)


def test_unknown_category():
    with pytest.raises(ValueError):
        filter_dataset(
            load_dataset(),
            category="unknown",
        )


def test_missing_dataset(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_dataset(tmp_path / "missing.json")


def test_empty_dataset(tmp_path):
    path = tmp_path / "empty.json"
    path.write_text("[]", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        load_dataset(path)


def test_duplicate_case_ids(tmp_path):
    case = load_dataset()[0].model_dump(mode="json")

    path = tmp_path / "duplicate.json"

    path.write_text(
        json.dumps([case, case]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Duplicate"):
        load_dataset(path)
