from typing import Literal

from sqlalchemy.orm import Session

from app.schemas import DashboardSummaryResponse
from app.services import get_dashboard_summary


def get_dashboard_summary_controller(
    db: Session,
    range_preset: Literal["7d", "30d", "90d"],
) -> DashboardSummaryResponse:
    return get_dashboard_summary(db, range_preset=range_preset)
