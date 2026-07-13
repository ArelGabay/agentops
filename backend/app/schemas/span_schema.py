from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.status_schema import normalize_status_payload

# This file defines the span data shapes used by the API
# for validation and responses.


class SpanCreate(BaseModel):
    trace_id: str
    name: str
    span_type: str
    provider: str | None = None
    status: Literal["success", "error", "timeout", "canceled", "in-progress"]
    raw_status: str | None = None
    started_at: datetime

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: float | None = None
    ended_at: datetime | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_span_status(cls, value: str) -> str:
        return normalize_status_payload(value)


class SpanUpdate(BaseModel):
    provider: str | None = None
    status: Literal["success", "error", "timeout", "canceled", "in-progress"]
    raw_status: str | None = None

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: float | None = None
    ended_at: datetime | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_span_status(cls, value: str) -> str:
        return normalize_status_payload(value)


class SpanResponse(BaseModel):
    id: str
    trace_id: str
    name: str
    span_type: str
    provider: str | None = None
    status: str
    raw_status: str | None = None
    started_at: datetime
    created_at: datetime

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: float | None = None
    ended_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class SpanReadResponse(BaseModel):
    id: str
    trace_id: str
    name: str
    span_type: str
    provider: str | None = None
    status: str
    raw_status: str | None = None
    started_at: datetime
    created_at: datetime

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: float | None = None
    ended_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
