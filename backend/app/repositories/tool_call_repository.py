from sqlalchemy.orm import Session

from app.models import ToolCall
from app.schemas import ToolCallCreate


def create_tool_call(db: Session, tool_call_data: ToolCallCreate) -> ToolCall:
    tool_call = ToolCall(**tool_call_data.model_dump())

    db.add(tool_call)
    db.commit()
    db.refresh(tool_call)

    return tool_call


def list_tool_calls_by_trace_id(db: Session, trace_id: str) -> list[ToolCall]:
    return (
        db.query(ToolCall)
        .filter(ToolCall.trace_id == trace_id)
        .order_by(ToolCall.created_at.asc())
        .all()
    )
