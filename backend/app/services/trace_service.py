from sqlalchemy.orm import Session

from app.models import Evaluation, Span, ToolCall, Trace
from app.repositories import (
    create_trace,
    update_trace,
    get_agent_by_id,
    get_trace_by_id,
    list_evaluations_by_trace_id,
    list_spans_by_trace_id,
    list_traces,
    list_tool_calls_by_trace_id
)
from app.schemas import TraceCreate, TraceUpdate
from app.services.errors import ResourceNotFoundError

# This service handles trace-related backend workflows.
# It decides how trace requests move between repositories and the rest of the app.


def ingest_trace(db: Session, trace_data: TraceCreate) -> Trace:
    # A trace must belong to a real agent, so we check that first
    # before creating a new trace record.
    agent = get_agent_by_id(db, trace_data.agent_id)

    if agent is None:
        raise ResourceNotFoundError("Agent not found")

    return create_trace(db, trace_data)


def finalize_trace(db: Session, trace_id: str, trace_data: TraceUpdate) -> Trace:
    trace = get_trace_by_id(db, trace_id)

    if trace is None:
        raise ResourceNotFoundError("Trace not found")

    return update_trace(db, trace, trace_data)


def get_recent_traces(db: Session, limit: int = 25) -> list[Trace]:
    # For the recent traces view, the service forwards the read request
    # to the repository without adding extra business rules yet.
    return list_traces(db, limit=limit)


def get_trace_detail(
    db: Session,
    trace_id: str,
) -> tuple[Trace | None, list[Span], list[Evaluation], list[ToolCall]]:
    # We fetch the main trace first because spans and evaluations only
    # make sense if the trace itself exists.
    trace = get_trace_by_id(db, trace_id)
    if trace is None:
        return None, [], [], []

    # Once the trace exists, collect its related spans and evaluations
    # so the detail view can return everything together.
    spans = list_spans_by_trace_id(db, trace_id)
    evaluations = list_evaluations_by_trace_id(db, trace_id)
    tool_calls = list_tool_calls_by_trace_id(db, trace_id)

    return trace, spans, evaluations, tool_calls
