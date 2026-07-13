from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas import SpanCreate, SpanResponse, SpanUpdate
from app.services import finalize_span, ingest_span, ResourceNotFoundError

# This controller handles span creation requests and maps service errors
# into HTTP responses.


def create_span_controller(db: Session, span_data: SpanCreate) -> SpanResponse:
    try:
        span = ingest_span(db, span_data)
    except ResourceNotFoundError as error:
        # The controller is the layer that turns a business-level "not found"
        # failure into an API-level 404 response.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error.detail,
        ) from error

    return SpanResponse.model_validate(span)


def update_span_controller(
    db: Session,
    span_id: str,
    span_data: SpanUpdate,
) -> SpanResponse:
    try:
        span = finalize_span(db, span_id, span_data)
    except ResourceNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error.detail,
        ) from error

    return SpanResponse.model_validate(span)
