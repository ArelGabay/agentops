from sqlalchemy.orm import Session

from app.models import Trace
from app.schemas import TraceCreate, TraceUpdate

# This repository handles trace database queries and persistence.

def create_trace(db: Session, trace_data: TraceCreate) -> Trace:
    trace = Trace(**trace_data.model_dump())

    db.add(trace)
    db.commit()
    db.refresh(trace)

    return trace


def update_trace(db: Session, trace: Trace, trace_data: TraceUpdate) -> Trace:
    update_data = trace_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(trace, field, value)

    db.add(trace)
    db.commit()
    db.refresh(trace)

    return trace


def list_traces(db: Session, limit: int = 25) -> list[Trace]:
    return (
        db.query(Trace)
        # The traces page should show the most recently executed traces first,
        # not just the rows that happened to be inserted most recently.
        .order_by(Trace.started_at.desc(), Trace.created_at.desc())
        .limit(limit)
        .all()
    )


def get_trace_by_id(db: Session, trace_id: str) -> Trace | None:
    return db.query(Trace).filter(Trace.id == trace_id).first()
