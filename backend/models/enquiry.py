from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class EnquiryType(str, Enum):
    PERSONAL_LOAN = "personal_loan"
    HOME_LOAN = "home_loan"
    BUSINESS_LOAN = "business_loan"
    CREDIT_CARD = "credit_card"
    GENERAL = "general"


class EnquiryStatus(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class CustomerEnquiryCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    customer_name: str = Field(
        min_length=2,
        max_length=100,
    )

    enquiry_type: EnquiryType

    message: str = Field(
        min_length=10,
        max_length=2000,
    )

    requested_amount: int | None = Field(
        default=None,
        gt=0,
        le=100_000_000,
    )


class CustomerEnquiry(CustomerEnquiryCreate):
    enquiry_id: str = Field(default_factory=lambda: str(uuid4()))

    status: EnquiryStatus = EnquiryStatus.NEW

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
