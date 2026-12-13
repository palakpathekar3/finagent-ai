from math import ceil

from fastapi import APIRouter, HTTPException, Query, status

from backend.models.enquiry import (
    CustomerEnquiry,
    CustomerEnquiryCreate,
    EnquiryStatus,
)
from backend.models.response import (
    APIResponse,
    PaginatedResponse,
    PaginationMeta,
)
from backend.services.enquiry_service import enquiry_service

router = APIRouter(
    prefix="/enquiries",
    tags=["Customer Enquiries"],
)


@router.post(
    "",
    response_model=APIResponse[CustomerEnquiry],
    status_code=status.HTTP_201_CREATED,
)
def create_enquiry(payload: CustomerEnquiryCreate):

    enquiry = enquiry_service.create_enquiry(payload)

    return APIResponse[CustomerEnquiry](
        message="Enquiry created successfully",
        data=enquiry,
    )


@router.get(
    "",
    response_model=PaginatedResponse[CustomerEnquiry],
)
def list_enquiries(
    enquiry_status: EnquiryStatus | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
):

    enquiries, total_items = enquiry_service.list_enquiries(
        status=enquiry_status,
        page=page,
        page_size=page_size,
    )

    return PaginatedResponse[CustomerEnquiry](
        message="Enquiries retrieved successfully",
        data=enquiries,
        pagination=PaginationMeta(
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=ceil(total_items / page_size),
        ),
    )


@router.get(
    "/{enquiry_id}",
    response_model=APIResponse[CustomerEnquiry],
)
def get_enquiry(enquiry_id: str):

    enquiry = enquiry_service.get_enquiry(enquiry_id)

    if enquiry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enquiry not found",
        )

    return APIResponse[CustomerEnquiry](
        message="Enquiry retrieved successfully",
        data=enquiry,
    )
