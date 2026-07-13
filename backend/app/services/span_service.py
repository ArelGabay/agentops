from sqlalchemy.orm import Session

from app.models import Span
from app.repositories import create_span, get_span_by_id, get_trace_by_id, update_span
from app.schemas import SpanCreate, SpanUpdate
from app.services.errors import ResourceNotFoundError

# This service handles span business logic before span data is stored.


def ingest_span(db: Session, span_data: SpanCreate) -> Span:
    # A span must belong to an existing trace, so the service checks that
    # relationship before creating the span row.
    trace = get_trace_by_id(db, span_data.trace_id)

    if trace is None:
        raise ResourceNotFoundError("Trace not found")

    return create_span(db, span_data)


def finalize_span(db: Session, span_id: str, span_data: SpanUpdate) -> Span:
    span = get_span_by_id(db, span_id)

    if span is None:
        raise ResourceNotFoundError("Span not found")

    return update_span(db, span, span_data)
