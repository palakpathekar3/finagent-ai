import logging

from fastapi import APIRouter, HTTPException

from backend.models.document import DocumentCatalogue
from backend.models.response import APIResponse
from backend.services.document_service import document_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Document Intelligence"],
)


@router.get(
    "",
    response_model=APIResponse[DocumentCatalogue],
)
def get_documents() -> APIResponse[DocumentCatalogue]:

    try:
        catalogue = document_service.get_catalogue()

        return APIResponse[DocumentCatalogue](
            success=True,
            message="Knowledge base retrieved successfully",
            data=catalogue,
        )

    except (RuntimeError, OSError, ValueError, KeyError) as exc:

        logger.exception("Knowledge base unavailable")

        raise HTTPException(
            status_code=503,
            detail="Knowledge base temporarily unavailable.",
        ) from exc
