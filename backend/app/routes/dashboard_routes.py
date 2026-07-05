from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import get_dashboard_summary_controller
from app.database import get_db_session
from app.schemas import DashboardSummaryResponse

# This route module registers dashboard endpoints and keeps HTTP-level
# query parameter wiring separate from dashboard business logic.


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    # The external query parameter stays named "range" while the Python
    # function uses a clearer local name for the preset value.
    range_preset: Literal["7d", "30d", "90d"] = Query("7d", alias="range"),
    db: Session = Depends(get_db_session),
) -> DashboardSummaryResponse:
    return get_dashboard_summary_controller(db, range_preset)
