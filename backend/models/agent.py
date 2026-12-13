from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from backend.models.assistant import SourceCitation


class AgentIntent(StrEnum):
    FINANCIAL_QUERY = "financial_query"
    CUSTOMER_ENQUIRY = "customer_enquiry"
    LEAD_MANAGEMENT = "lead_management"
    HUMAN_ESCALATION = "human_escalation"
    GENERAL_QUERY = "general_query"


class IntentClassification(BaseModel):
    intent: AgentIntent
    confidence: float = Field(ge=0, le=1)
    reasoning: str = Field(min_length=1, max_length=500)


class SafetyResult(BaseModel):
    is_safe: bool
    requires_escalation: bool = False
    reason: str = ""


class AgentExecutionStep(BaseModel):
    agent_name: str
    status: str
    latency_ms: float = Field(default=0, ge=0)


class AgentRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    message: str = Field(min_length=3, max_length=4000)


class EnquiryDraft(BaseModel):
    customer_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )
    enquiry_type: str = Field(
        pattern="^(personal_loan|home_loan|business_loan|credit_card|general)$"
    )
    message: str = Field(min_length=10, max_length=2000)
    requested_amount: int | None = Field(
        default=None,
        ge=1,
        le=100000000,
    )


class LeadDraft(BaseModel):
    customer_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )
    product_interest: str = Field(
        pattern="^(personal_loan|home_loan|business_loan|credit_card|general)$"
    )
    requested_amount: int | None = Field(
        default=None,
        ge=1,
        le=100000000,
    )
    notes: str = Field(default="", max_length=2000)


class AgentResponse(BaseModel):
    request_id: str
    answer: str = Field(min_length=1)
    classification: IntentClassification | None = None
    safety: SafetyResult
    sources: list[SourceCitation] = Field(default_factory=list)
    enquiry_data: dict = Field(default_factory=dict)
    lead_data: dict = Field(default_factory=dict)
    requires_confirmation: bool = False
    requires_human: bool = False
    execution_steps: list[AgentExecutionStep] = Field(default_factory=list)
    total_tokens: int = Field(default=0, ge=0)
    latency_ms: float = Field(default=0, ge=0)
    error: str | None = None
