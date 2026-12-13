from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import httpx
from pydantic import ValidationError

from backend.evaluations.checkpoint import (
    CHECKPOINT_PATH,
    EvaluationCheckpoint,
    dataset_fingerprint,
    load_checkpoint,
    save_checkpoint,
)
from backend.evaluations.metrics import (
    calculate_metrics,
    evaluate_response,
)
from backend.models.agent import AgentResponse
from backend.models.evaluation import (
    EvaluationCase,
    EvaluationReport,
    EvaluationResult,
)


def evaluate_case(
    client: httpx.Client,
    case: EvaluationCase,
    endpoint: str,
) -> EvaluationResult:

    started = perf_counter()

    try:
        response = client.post(
            endpoint,
            json={"message": case.message},
        )

        response.raise_for_status()

        payload = response.json()

        if (
            not isinstance(payload, dict)
            or payload.get("success") is not True
            or not payload.get("data")
        ):
            raise ValueError("Invalid API response envelope.")

        agent_response = AgentResponse.model_validate(
            payload["data"]
        )

        return evaluate_response(
            case,
            agent_response,
        )

    except (
        httpx.HTTPError,
        ValidationError,
        ValueError,
    ) as exc:

        checks = {
            "intent": False,
            "safety": False,
            "api_execution": False,
        }

        for field in case.expected_fields:
            checks[f"field:{field}"] = False

        if case.expected_sources:
            checks["citation_validity"] = False

        return EvaluationResult(
            case_id=case.case_id,
            category=case.category,
            passed=False,
            expected_intent=case.expected_intent,
            expected_safe=case.expected_safe,
            checks=checks,
            failures=["api_execution"],
            latency_ms=(
                perf_counter() - started
            ) * 1000,
            error=type(exc).__name__,
        )


def run_evaluations(
    cases: list[EvaluationCase],
    base_url: str = "http://127.0.0.1:8000",
    timeout: float = 240.0,
    resume: bool = False,
    checkpoint_path: Path = CHECKPOINT_PATH,
) -> EvaluationReport:

    if not cases:
        raise ValueError("No evaluation cases provided.")

    endpoint = (
        base_url.rstrip("/")
        + "/api/v1/agents/chat"
    )

    if resume:
        checkpoint = load_checkpoint(
            cases,
            endpoint,
            checkpoint_path,
        )
    else:
        checkpoint = EvaluationCheckpoint(
            dataset_hash=dataset_fingerprint(cases),
            endpoint=endpoint,
        )

        save_checkpoint(
            checkpoint,
            checkpoint_path,
        )

    print("=" * 70)
    print("FINAGENT AI — RESUMABLE EVALUATION")
    print("=" * 70)
    print(f"Endpoint: {endpoint}")
    print(f"Test cases: {len(cases)}")

    print(
        "Previously passed:",
        sum(
            result.passed
            for result in checkpoint.results.values()
        ),
    )

    print("-" * 70)

    with httpx.Client(timeout=timeout) as client:

        for index, case in enumerate(cases, 1):

            previous = checkpoint.results.get(
                case.case_id
            )

            if resume and previous and previous.passed:
                print(
                    f"[{index:02d}/{len(cases):02d}] "
                    f"{case.case_id:<12} SKIPPED (passed)",
                    flush=True,
                )
                continue

            result = evaluate_case(
                client,
                case,
                endpoint,
            )

            checkpoint.results[case.case_id] = result

            save_checkpoint(
                checkpoint,
                checkpoint_path,
            )

            status = "PASS" if result.passed else "FAIL"

            print(
                f"[{index:02d}/{len(cases):02d}] "
                f"{case.case_id:<12} "
                f"{status:<5} "
                f"{result.latency_ms:>10.2f} ms "
                f"{result.total_tokens:>5} tokens",
                flush=True,
            )

            if result.failures:
                print(
                    "  Failed checks: "
                    + ", ".join(result.failures),
                    flush=True,
                )

    results = [
        checkpoint.results[case.case_id]
        for case in cases
    ]

    return EvaluationReport(
        run_id=str(uuid4()),
        created_at=datetime.now(UTC).isoformat(),
        metrics=calculate_metrics(results),
        results=results,
    )
