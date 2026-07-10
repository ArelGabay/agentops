from sqlalchemy.orm import Session

from app.schemas import ToolCallCreate, ToolCallResponse
from app.services import ingest_tool_call

def create_tool_call_controller(
    db: Session,
    tool_call_data: ToolCallCreate,
) -> ToolCallResponse:
    tool_call = ingest_tool_call(db, tool_call_data)
    return ToolCallResponse.model_validate(tool_call)
