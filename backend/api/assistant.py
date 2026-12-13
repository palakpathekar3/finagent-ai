import logging

import httpx
from fastapi import APIRouter, HTTPException
from google.genai import errors

from backend.models.assistant import (
    AssistantRequest,
    AssistantResponse,
)
from backend.models.response import APIResponse
from backend.rag.pipeline import rag_pipeline

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/assistant",
    tags=["AI Assistant"],
)


@router.post(
    "/chat",
    response_model=APIResponse[AssistantResponse],
)
def chat(
    request: AssistantRequest,
) -> APIResponse[AssistantResponse]:

    try:
        response = rag_pipeline.generate_response(request)

        return APIResponse[AssistantResponse](
            success=True,
            message="AI response generated successfully",
            data=response,
        )

    except errors.APIError as exc:
        logger.warning(
            "Gemini API failure: %s",
            exc.code,
        )

        if exc.code == 429:
            raise HTTPException(
                status_code=429,
                detail="AI rate limit reached. Try again later.",
            ) from exc

        raise HTTPException(
            status_code=503,
            detail="AI service temporarily unavailable.",
        ) from exc

    except (httpx.TimeoutException, TimeoutError) as exc:
        raise HTTPException(
            status_code=504,
            detail="AI response timed out.",
        ) from exc

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to AI service.",
        ) from exc

    except RuntimeError as exc:
        logger.warning("LLM service unavailable")

        raise HTTPException(
            status_code=503,
            detail="AI service unavailable.",
        ) from exc
