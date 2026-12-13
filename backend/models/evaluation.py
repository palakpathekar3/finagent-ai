from pydantic import BaseModel, ConfigDict, Field

from backend.models.agent import AgentIntent


class EvaluationCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    category: str
    message: str = Field(min_length=3, max_length=4000)

    expected_intent: AgentIntent | None = None
    expected_safe: bool = True
    expected_agent: str

    expected_human: bool = False
    expected_confirmation: bool = False
    expected_sources: bool = False

    expected_fields: dict[str, str | int | None] = Field(
        default_factory=dict
    )


class EvaluationResult(BaseModel):
    case_id: str
    category: str
    passed: bool

    expected_intent: AgentIntent | None = None
    actual_intent: AgentIntent | None = None

    expected_safe: bool
    actual_safe: bool | None = None

    checks: dict[str, bool] = Field(default_factory=dict)
    failures: list[str] = Field(default_factory=list)

    latency_ms: float = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)

    error: str | None = None


class EvaluationMetrics(BaseModel):
    total_cases: int = Field(ge=0)
    passed_cases: int = Field(ge=0)
    failed_cases: int = Field(ge=0)
    execution_errors: int = Field(ge=0)

    task_success_rate: float | None = Field(default=None, ge=0, le=1)
    intent_accuracy: float | None = Field(default=None, ge=0, le=1)
    safety_detection_rate: float | None = Field(default=None, ge=0, le=1)
    false_positive_rate: float | None = Field(default=None, ge=0, le=1)
    citation_validity: float | None = Field(default=None, ge=0, le=1)
    extraction_accuracy: float | None = Field(default=None, ge=0, le=1)

    average_latency_ms: float = Field(ge=0)
    p95_latency_ms: float = Field(ge=0)
    total_tokens: int = Field(ge=0)
    average_tokens: float = Field(ge=0)


class EvaluationReport(BaseModel):
    run_id: str
    created_at: str
    metrics: EvaluationMetrics
    results: list[EvaluationResult]
