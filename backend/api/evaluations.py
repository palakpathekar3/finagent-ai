from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import ValidationError

from backend.models.evaluation import EvaluationReport
from backend.models.response import APIResponse
from backend.services.evaluation_service import (
    get_latest_report,
    get_report,
    list_reports,
)

router = APIRouter(
    prefix="/evaluations",
    tags=["Evaluations"],
)


@router.get("/latest")
def latest_evaluation() -> APIResponse[EvaluationReport]:
    try:
        report = get_latest_report()

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="No full evaluation report found",
        ) from exc

    except (OSError, ValidationError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Evaluation report unavailable",
        ) from exc

    return APIResponse(
        success=True,
        message="Latest full evaluation retrieved",
        data=report,
    )


@router.get("")
def evaluation_history(
    limit: int = Query(default=20, ge=1, le=100),
) -> APIResponse[list[dict]]:

    return APIResponse(
        success=True,
        message="Evaluation history retrieved",
        data=list_reports(limit),
    )


@router.get("/{run_id}")
def evaluation_detail(
    run_id: UUID,
) -> APIResponse[EvaluationReport]:

    try:
        report = get_report(run_id)

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Evaluation report not found",
        ) from exc

    except (OSError, ValidationError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Evaluation report unavailable",
        ) from exc

    return APIResponse(
        success=True,
        message="Evaluation report retrieved",
        data=report,
    )
