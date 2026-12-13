from datetime import UTC, datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from backend.models.enquiry import EnquiryType


class LeadStatus(str, Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    CONVERTED = "converted"
    CLOSED = "closed"


class LeadPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class LeadSource(str, Enum):
    WEBSITE = "website"
    AI_ASSISTANT = "ai_assistant"
    REFERRAL = "referral"
    MANUAL = "manual"


class LeadCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    customer_name: str = Field(
        min_length=2,
        max_length=100,
    )

    product_interest: EnquiryType

    source: LeadSource = LeadSource.WEBSITE

    requested_amount: int | None = Field(
        default=None,
        gt=0,
        le=100_000_000,
    )

    enquiry_id: UUID | None = None

    notes: str | None = Field(
        default=None,
        max_length=2000,
    )


class Lead(LeadCreate):
    lead_id: UUID = Field(default_factory=uuid4)

    status: LeadStatus = LeadStatus.NEW

    priority: LeadPriority = LeadPriority.MEDIUM

    assigned_to: str | None = None

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class LeadUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    status: LeadStatus | None = None

    priority: LeadPriority | None = None

    assigned_to: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    notes: str | None = Field(
        default=None,
        max_length=2000,
    )
