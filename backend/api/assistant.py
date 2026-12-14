from fastapi import APIRouter, HTTPException

from backend.models.assistant import (
    AssistantRequest,
    AssistantResponse,
)
from backend.models.response import APIResponse

router = APIRouter(
    prefix="/assistant",
    tags=["AI Assistant"],
)


@router.post(
    "/chat",
    response_model=APIResponse[AssistantResponse],
    deprecated=True,
    status_code=410,
)
def chat(
    request: AssistantRequest,
) -> APIResponse[AssistantResponse]:
    raise HTTPException(
        status_code=410,
        detail=(
            "This endpoint has been retired. "
            "Use /api/v1/agents/chat for the "
            "safety-validated assistant workflow."
        ),
    )
