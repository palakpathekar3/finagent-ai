from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter, sleep
from uuid import uuid4

import httpx
from pydantic import ValidationError

from backend.core.config import get_settings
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
        for attempt in range(3):
            response = client.post(
                endpoint,
                json={"message": case.message},
            )

            if response.status_code != 429 or attempt == 2:
                break

            try:
                error = response.json().get("error")
            except (ValueError, AttributeError):
                break

            if (
                not isinstance(error, dict)
                or error.get("code") != "RATE_LIMIT_EXCEEDED"
            ):
                break

            try:
                delay = int(
                    response.headers.get("Retry-After", "60")
                )
            except ValueError:
                delay = 60

            delay = max(1, min(delay, 60))

            print(
                f"  Rate limited. Waiting {delay}s.",
                flush=True,
            )

            sleep(delay + 0.1)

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

    trusted_urls = {
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    }

    base_url = base_url.rstrip("/")

    if base_url not in trusted_urls:
        raise ValueError(
            "Evaluation backend URL is not trusted."
        )

    key = get_settings().internal_api_key

    if key is None or not key.get_secret_value():
        raise RuntimeError(
            "Evaluation authentication is not configured."
        )

    endpoint = base_url + "/api/v1/agents/chat"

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

    with httpx.Client(
        timeout=timeout,
        follow_redirects=False,
        trust_env=False,
        headers={"X-API-Key": key.get_secret_value()},
    ) as client:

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
