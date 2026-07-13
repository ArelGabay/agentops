from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import create_span_controller, update_span_controller
from app.database import get_db_session
from app.schemas import SpanCreate, SpanResponse, SpanUpdate

# This route module registers the span ingestion endpoint.

router = APIRouter(prefix="/spans", tags=["Spans"])


@router.post("", response_model=SpanResponse, status_code=status.HTTP_201_CREATED)
def create_span(
    span_data: SpanCreate,
    db: Session = Depends(get_db_session),
) -> SpanResponse:
    return create_span_controller(db, span_data)


@router.patch("/{span_id}", response_model=SpanResponse)
def update_span(
    span_id: str,
    span_data: SpanUpdate,
    db: Session = Depends(get_db_session),
) -> SpanResponse:
    return update_span_controller(db, span_id, span_data)
