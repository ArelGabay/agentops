from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

# This file defines the tool-call data shapes used by the API
# for validation and responses.


class ToolCallCreate(BaseModel):
    trace_id: str
    span_id: str | None = None

    tool_name: str
    tool_call_source: Literal["observed", "provider_declared"]
    status: Literal["success", "error", "timeout", "canceled", "in-progress"]

    input_payload: str | None = None
    output_payload: str | None = None
    latency_ms: int | None = None


class ToolCallResponse(BaseModel):
    id: str
    trace_id: str
    span_id: str | None = None

    tool_name: str
    tool_call_source: str
    status: str

    input_payload: str | None = None
    output_payload: str | None = None
    latency_ms: int | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)