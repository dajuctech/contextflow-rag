from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from contextflow_rag.retrieval.queries import Filters


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProductFilters(StrictModel):
    category: str | None = Field(default=None, max_length=64)
    max_price: Decimal | None = Field(default=None, ge=0, allow_inf_nan=False)
    min_ram: int | None = Field(default=None, ge=0, le=1024)
    in_stock: bool = False


class SearchRequest(StrictModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=20)
    knowledge_base_id: str | None = Field(default=None, max_length=64)
    category: str | None = Field(default=None, max_length=64)
    file_type: Literal["pdf", "txt", "md", "csv", "json"] | None = None
    language: str | None = Field(default=None, max_length=16)

    created_after: datetime | None = None

    def filters(self) -> Filters:
        return Filters(**self.model_dump(exclude={"query", "top_k"}))


class ChatRequest(StrictModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=20)
    knowledge_base_id: str | None = Field(default="techmart-public", max_length=64)
    conversation_id: str | None = Field(default=None, max_length=36)
    product_filters: ProductFilters | None = None


class SearchResponse(StrictModel):
    results: list[dict]
    method: str


class ChatResponse(StrictModel):
    answer: str
    citations: list[dict]
    status: str
    retrieval_method: str
    conversation_id: str
    message_id: str
    retrieved_chunk_ids: list[str]
    context_chunk_ids: list[str]
    usage: dict
    generation_ms: float | None = None


class KnowledgeBaseCreate(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    name: str = Field(min_length=1, max_length=128)
    visibility: Literal["public", "internal"] = "internal"


class DocumentPatch(StrictModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    category: str | None = Field(default=None, max_length=64)
    language: str | None = Field(default=None, min_length=1, max_length=16)

    @field_validator("title", "language")
    @classmethod
    def no_blank(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Value cannot be blank")
        return value


class PermissionUpdate(StrictModel):
    can_read: bool
    can_write: bool = False


class UserUpdate(StrictModel):
    role: Literal["customer", "employee", "knowledge_manager", "admin", "auditor", "agent_service"]
    active: bool = True


class FeedbackRequest(StrictModel):
    message_id: str = Field(max_length=36)
    rating: Literal[
        "helpful", "incorrect", "missing_information", "incorrect_citation", "irrelevant"
    ]


class EvaluationRequest(StrictModel):
    generate_answers: bool = False
    top_k: int = Field(default=5, ge=1, le=20)
