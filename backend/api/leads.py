from math import ceil
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import ValidationError

from backend.models.lead import (
    Lead,
    LeadCreate,
    LeadPriority,
    LeadStatus,
    LeadUpdate,
)
from backend.models.response import (
    APIResponse,
    PaginatedResponse,
    PaginationMeta,
)
from backend.services.enquiry_service import enquiry_service
from backend.services.lead_service import lead_service

router = APIRouter(
    prefix="/leads",
    tags=["Lead Management"],
)


@router.post(
    "",
    response_model=APIResponse[Lead],
    status_code=status.HTTP_201_CREATED,
)
def create_lead(payload: LeadCreate):

    if payload.enquiry_id is not None:
        enquiry = enquiry_service.get_enquiry(str(payload.enquiry_id))

        if enquiry is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Referenced enquiry not found",
            )

    lead = lead_service.create_lead(payload)

    return APIResponse[Lead](
        message="Lead created successfully",
        data=lead,
    )


@router.get(
    "",
    response_model=PaginatedResponse[Lead],
)
def list_leads(
    lead_status: LeadStatus | None = None,
    priority: LeadPriority | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
):

    leads, total_items = lead_service.list_leads(
        status=lead_status,
        priority=priority,
        page=page,
        page_size=page_size,
    )

    return PaginatedResponse[Lead](
        message="Leads retrieved successfully",
        data=leads,
        pagination=PaginationMeta(
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=ceil(total_items / page_size),
        ),
    )


@router.get(
    "/{lead_id}",
    response_model=APIResponse[Lead],
)
def get_lead(lead_id: UUID):

    lead = lead_service.get_lead(lead_id)

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return APIResponse[Lead](
        message="Lead retrieved successfully",
        data=lead,
    )


@router.patch(
    "/{lead_id}",
    response_model=APIResponse[Lead],
)
def update_lead(
    lead_id: UUID,
    payload: LeadUpdate,
):

    try:
        lead = lead_service.update_lead(
            lead_id,
            payload,
        )

    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Invalid lead update",
        ) from exc

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return APIResponse[Lead](
        message="Lead updated successfully",
        data=lead,
    )
