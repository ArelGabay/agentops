from datetime import datetime
from decimal import Decimal

from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.evaluation_schema import EvaluationReadResponse
from app.schemas.span_schema import SpanReadResponse
from app.schemas.status_schema import normalize_status_payload
from app.schemas.tool_call_schema import ToolCallResponse

# This file defines the trace data shapes used by the API
# for validation and responses.


class TraceCreate(BaseModel):
    agent_id: str
    provider: str | None = None
    status: Literal["success", "error", "timeout", "canceled", "in-progress"]
    raw_status: str | None = None
    started_at: datetime

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: Decimal | None = None
    ended_at: datetime | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_trace_status(cls, value: str) -> str:
        return normalize_status_payload(value)


class TraceUpdate(BaseModel):
    provider: str | None = None
    status: Literal["success", "error", "timeout", "canceled", "in-progress"] | None = None
    raw_status: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: Decimal | None = None
    ended_at: datetime | None = None

    @model_validator(mode="before")
    @classmethod
    def normalize_trace_status(cls, value: object) -> object:
        if not isinstance(value, dict):
            return value

        if "status" not in value or value["status"] is None:
            return value

        normalized = dict(value)
        normalized["status"] = normalize_status_payload(value["status"])
        return normalized


class TraceResponse(BaseModel):
    id: str
    agent_id: str
    provider: str | None = None
    status: str
    raw_status: str | None = None
    started_at: datetime
    created_at: datetime

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: Decimal | None = None
    ended_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TraceListResponse(BaseModel):
    id: str
    agent_id: str
    provider: str | None = None
    status: str
    raw_status: str | None = None
    started_at: datetime
    created_at: datetime

    input_text: str | None = None
    output_text: str | None = None
    latency_ms: int | None = None
    total_tokens: int | None = None
    total_cost: Decimal | None = None
    ended_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TraceDetailResponse(TraceListResponse):
    spans: list[SpanReadResponse]
    evaluations: list[EvaluationReadResponse]
    tool_calls: list[ToolCallResponse]
