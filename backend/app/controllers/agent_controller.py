from sqlalchemy.orm import Session

from app.schemas import AgentSummaryResponse
from app.services import get_agents_summary

# This controller bridges the agents route layer to the service layer
# and returns the API-ready summary response.


def get_agents_summary_controller(db: Session) -> list[AgentSummaryResponse]:
    return get_agents_summary(db)
