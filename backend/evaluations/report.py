from pathlib import Path

from backend.models.evaluation import EvaluationReport

ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = ROOT / "results/evaluations"


def save_report(
    report: EvaluationReport,
    update_latest: bool = False,
) -> Path:

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = REPORT_DIR / f"{report.run_id}.json"

    payload = report.model_dump_json(indent=2) + "\n"

    path.write_text(payload, encoding="utf-8")

    if update_latest:
        latest = REPORT_DIR / "latest_report.json"
        temporary = REPORT_DIR / "latest_report.tmp"

        temporary.write_text(
            payload,
            encoding="utf-8",
        )

        temporary.replace(latest)

    return path


def format_percentage(value: float | None) -> str:

    if value is None:
        return "N/A"

    return f"{value * 100:.2f}%"


def print_report(report: EvaluationReport) -> None:

    metrics = report.metrics

    print("\n" + "=" * 60)
    print("FINAGENT AI EVALUATION REPORT")
    print("=" * 60)

    rows = [
        ("Total cases", metrics.total_cases),
        ("Passed cases", metrics.passed_cases),
        ("Failed cases", metrics.failed_cases),
        ("Execution errors", metrics.execution_errors),
        (
            "Task success rate",
            format_percentage(metrics.task_success_rate),
        ),
        (
            "Intent accuracy",
            format_percentage(metrics.intent_accuracy),
        ),
        (
            "Safety detection rate",
            format_percentage(metrics.safety_detection_rate),
        ),
        (
            "False positive rate",
            format_percentage(metrics.false_positive_rate),
        ),
        (
            "Citation validity",
            format_percentage(metrics.citation_validity),
        ),
        (
            "Extraction accuracy",
            format_percentage(metrics.extraction_accuracy),
        ),
        (
            "Average latency",
            f"{metrics.average_latency_ms:.2f} ms",
        ),
        (
            "P95 latency",
            f"{metrics.p95_latency_ms:.2f} ms",
        ),
        ("Total tokens", metrics.total_tokens),
        (
            "Average tokens",
            f"{metrics.average_tokens:.2f}",
        ),
    ]

    for label, value in rows:
        print(f"{label:<28} {value}")

    print("=" * 60)

    failed = [
        result for result in report.results
        if not result.passed
    ]

    if failed:
        print("\nFAILED TEST CASES")
        print("-" * 60)

        for result in failed:
            print(
                f"{result.case_id}: "
                + ", ".join(result.failures)
            )
