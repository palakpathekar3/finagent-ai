from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    code: str
    message: str
    field: str | None = None


class APIResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: T | None = None
    error: ErrorDetail | None = None


class PaginationMeta(BaseModel):
    page: int = Field(default=1, ge=1)

    page_size: int = Field(
        default=10,
        ge=1,
        le=100,
    )

    total_items: int = Field(ge=0)
    total_pages: int = Field(ge=0)


class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: list[T]
    pagination: PaginationMeta
