from pathlib import Path
from uuid import UUID

from pydantic import ValidationError

from backend.evaluations.report import REPORT_DIR
from backend.models.evaluation import EvaluationReport


def read_report(path: Path) -> EvaluationReport:
    return EvaluationReport.model_validate_json(
        path.read_text(encoding="utf-8")
    )


def get_latest_report() -> EvaluationReport:
    return read_report(
        REPORT_DIR / "latest_report.json"
    )


def get_report(run_id: UUID) -> EvaluationReport:
    return read_report(
        REPORT_DIR / f"{run_id}.json"
    )


def list_reports(limit: int = 20) -> list[dict]:
    if not REPORT_DIR.exists():
        return []

    reports = []

    for path in REPORT_DIR.glob("*.json"):

        try:
            UUID(path.stem)
        except ValueError:
            continue

        try:
            report = read_report(path)
        except (OSError, ValidationError):
            continue

        reports.append({
            "run_id": report.run_id,
            "created_at": report.created_at,
            "metrics": report.metrics.model_dump(
                mode="json"
            ),
        })

    reports.sort(
        key=lambda report: report["created_at"],
        reverse=True,
    )

    return reports[:limit]
