from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class AssistantRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    message: str = Field(
        min_length=3,
        max_length=4000
    )

    session_id: UUID | None = None



class SourceCitation(BaseModel):
    citation_id: str
    source: str
    chunk_id: str
    score: float
    page: int | None = None


class AssistantResponse(BaseModel):
    sources: list[SourceCitation] = Field(
        default_factory=list
    )
    retrieval_latency_ms: float = Field(
        default=0, ge=0
    )
    retrieved_chunks: int = Field(default=0, ge=0)
    rag_enabled: bool = False

    session_id: UUID = Field(default_factory=uuid4)

    answer: str = Field(min_length=1)

    model: str

    provider: str = "gemini"

    input_tokens: int = Field(default=0, ge=0)

    output_tokens: int = Field(default=0, ge=0)

    total_tokens: int = Field(default=0, ge=0)

    latency_ms: float = Field(default=0, ge=0)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
