from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import create_tool_call_controller
from app.database import get_db_session
from app.schemas import ToolCallCreate, ToolCallResponse

router = APIRouter(prefix="/tool-calls", tags=["tool-calls"])


@router.post(
    "",
    response_model=ToolCallResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_tool_call(
    tool_call_data: ToolCallCreate,
    db: Session = Depends(get_db_session),
) -> ToolCallResponse:
    return create_tool_call_controller(db, tool_call_data)
