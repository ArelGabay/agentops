from sqlalchemy.orm import Session

from app.models import ToolCall
from app.repositories import (
    create_tool_call,
    get_trace_by_id,
    list_tool_calls_by_trace_id,
)
from app.schemas import ToolCallCreate
from app.services.errors import ResourceNotFoundError


def ingest_tool_call(db: Session, tool_call_data: ToolCallCreate) -> ToolCall:
    trace = get_trace_by_id(db, tool_call_data.trace_id)

    if trace is None:
        raise ResourceNotFoundError("Trace not found")
    
    return create_tool_call(db, tool_call_data)


def get_tool_calls_for_trace(db: Session, trace_id: str) -> list[ToolCall]:
    return list_tool_calls_by_trace_id(db, trace_id)
