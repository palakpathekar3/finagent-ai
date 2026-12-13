import json
from pathlib import Path

from pydantic import TypeAdapter

from backend.models.evaluation import EvaluationCase

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DATASET = (
    ROOT / "data/evaluation/test_cases.json"
)


def load_dataset(
    path: Path = DEFAULT_DATASET,
) -> list[EvaluationCase]:

    if not path.is_file():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {path}"
        )

    raw_data = json.loads(
        path.read_text(encoding="utf-8")
    )

    adapter = TypeAdapter(list[EvaluationCase])
    cases = adapter.validate_python(raw_data)

    if not cases:
        raise ValueError("Evaluation dataset is empty.")

    case_ids = [case.case_id for case in cases]

    if len(case_ids) != len(set(case_ids)):
        raise ValueError(
            "Duplicate evaluation case IDs detected."
        )

    return cases


def filter_dataset(
    cases: list[EvaluationCase],
    category: str | None = None,
    limit: int | None = None,
) -> list[EvaluationCase]:

    if limit is not None and limit < 1:
        raise ValueError("Limit must be positive.")

    selected = [
        case for case in cases
        if category is None or case.category == category
    ]

    if not selected:
        raise ValueError("No matching evaluation cases.")

    if limit is not None:
        selected = selected[:limit]

    return selected
