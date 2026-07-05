from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import get_agents_summary_controller
from app.database import get_db_session
from app.schemas import AgentSummaryResponse

# This route module registers the API endpoint for the Agents page summary.


router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("/summary", response_model=list[AgentSummaryResponse])
def get_agents_summary(
    db: Session = Depends(get_db_session),
) -> list[AgentSummaryResponse]:
    return get_agents_summary_controller(db)
