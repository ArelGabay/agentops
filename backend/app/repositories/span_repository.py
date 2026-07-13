from sqlalchemy.orm import Session

from app.models import Span
from app.schemas import SpanCreate, SpanUpdate

# This repository handles span database queries and persistence.

def create_span(db: Session, span_data: SpanCreate) -> Span:
    span = Span(**span_data.model_dump())

    db.add(span)
    db.commit()
    db.refresh(span)

    return span


def get_span_by_id(db: Session, span_id: str) -> Span | None:
    return db.query(Span).filter(Span.id == span_id).first()


def update_span(db: Session, span: Span, span_data: SpanUpdate) -> Span:
    for field, value in span_data.model_dump(exclude_unset=True).items():
        setattr(span, field, value)

    db.add(span)
    db.commit()
    db.refresh(span)

    return span


def list_spans_by_trace_id(db: Session, trace_id: str) -> list[Span]:
    return (
        db.query(Span)
        .filter(Span.trace_id == trace_id)
        .order_by(Span.started_at.asc())
        .all()
    )
