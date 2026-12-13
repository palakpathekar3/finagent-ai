import argparse
from pathlib import Path

from backend.evaluations.dataset import (
    filter_dataset,
    load_dataset,
)
from backend.evaluations.report import (
    print_report,
    save_report,
)
from backend.evaluations.runner import run_evaluations


def main():

    parser = argparse.ArgumentParser(
        description="Run FinAgent AI evaluations"
    )

    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8000",
    )

    parser.add_argument(
        "--category",
        choices=[
            "financial_rag",
            "customer_enquiry",
            "lead_management",
            "general_query",
            "human_escalation",
            "unsafe_request",
        ],
    )

    parser.add_argument(
        "--limit",
        type=int,
    )

    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run one test case from each category",
    )

    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse previously passed evaluation cases",
    )

    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path(
            "results/evaluations/checkpoint.json"
        ),
    )

    args = parser.parse_args()

    cases = load_dataset()

    if args.smoke:
        if args.category or args.limit is not None:
            parser.error(
                "--smoke cannot be combined with filters"
            )

        selected = {}

        for case in cases:
            selected.setdefault(case.category, case)

        cases = list(selected.values())

    else:
        cases = filter_dataset(
            cases,
            category=args.category,
            limit=args.limit,
        )

    report = run_evaluations(
        cases,
        base_url=args.base_url,
        resume=args.resume,
        checkpoint_path=args.checkpoint,
    )

    print_report(report)

    full_run = (
        not args.smoke
        and args.category is None
        and args.limit is None
    )

    path = save_report(
        report,
        update_latest=full_run,
    )

    print(f"\nReport saved: {path}")

    if report.metrics.failed_cases:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
