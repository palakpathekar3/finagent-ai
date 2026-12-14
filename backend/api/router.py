from fastapi import APIRouter, Depends

from backend.api.agents import router as agents_router
from backend.api.assistant import router as assistant_router
from backend.api.documents import router as documents_router
from backend.api.enquiries import router as enquiry_router
from backend.api.evaluations import router as evaluations_router
from backend.api.leads import router as lead_router
from backend.security.auth import require_api_key

api_router = APIRouter(
    prefix="/api/v1",
    dependencies=[Depends(require_api_key)],
)

api_router.include_router(enquiry_router)
api_router.include_router(lead_router)

api_router.include_router(assistant_router)

api_router.include_router(documents_router)

api_router.include_router(agents_router)

api_router.include_router(evaluations_router)
