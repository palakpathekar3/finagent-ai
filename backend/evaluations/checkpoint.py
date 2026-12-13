import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pydantic import BaseModel, Field

from backend.models.evaluation import (
    EvaluationCase,
    EvaluationResult,
)

ROOT = Path(__file__).resolve().parents[2]

CHECKPOINT_PATH = (
    ROOT / "results/evaluations/checkpoint.json"
)


class EvaluationCheckpoint(BaseModel):
    dataset_hash: str
    endpoint: str
    results: dict[str, EvaluationResult] = Field(
        default_factory=dict
    )


def dataset_fingerprint(
    cases: list[EvaluationCase],
) -> str:

    payload = json.dumps(
        [
            case.model_dump(mode="json")
            for case in cases
        ],
        sort_keys=True,
        ensure_ascii=False,
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


def save_checkpoint(
    checkpoint: EvaluationCheckpoint,
    path: Path = CHECKPOINT_PATH,
) -> None:

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
    ) as temporary:

        temporary.write(
            checkpoint.model_dump_json(indent=2)
        )

        temporary_path = Path(temporary.name)

    temporary_path.replace(path)


def load_checkpoint(
    cases: list[EvaluationCase],
    endpoint: str,
    path: Path = CHECKPOINT_PATH,
) -> EvaluationCheckpoint:

    fingerprint = dataset_fingerprint(cases)

    if not path.exists():
        return EvaluationCheckpoint(
            dataset_hash=fingerprint,
            endpoint=endpoint,
        )

    checkpoint = (
        EvaluationCheckpoint.model_validate_json(
            path.read_text(encoding="utf-8")
        )
    )

    if checkpoint.dataset_hash != fingerprint:
        raise ValueError(
            "Checkpoint dataset mismatch"
        )

    if checkpoint.endpoint != endpoint:
        raise ValueError(
            "Checkpoint endpoint mismatch"
        )

    valid_ids = {
        case.case_id for case in cases
    }

    for case_id, result in checkpoint.results.items():
        if (
            case_id not in valid_ids
            or result.case_id != case_id
        ):
            raise ValueError(
                "Invalid checkpoint result"
            )

    return checkpoint
