from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas import (
    TraceCreate,
    TraceUpdate,
    TraceDetailResponse,
    TraceListResponse,
    TraceResponse,
)
from app.services import (
    ResourceNotFoundError,
    get_recent_traces,
    get_trace_detail,
    ingest_trace,
    finalize_trace,
)

# This controller handles trace request/response flow and converts
# service-layer results into API response models.


def create_trace_controller(db: Session, trace_data: TraceCreate) -> TraceResponse:
    try:
        trace = ingest_trace(db, trace_data)
    except ResourceNotFoundError as error:
        # Services stay HTTP-agnostic, so the controller decides how a missing
        # dependency becomes a concrete API response.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error.detail,
        ) from error

    return TraceResponse.model_validate(trace)


def update_trace_controller(
    db: Session,
    trace_id: str,
    trace_data: TraceUpdate,
) -> TraceResponse:
    try:
        trace = finalize_trace(db, trace_id, trace_data)
    except ResourceNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error.detail,
        ) from error

    return TraceResponse.model_validate(trace)


def list_traces_controller(db: Session, limit: int = 25) -> list[TraceListResponse]:
    # The controller keeps the route layer clean by shaping the list response
    # here instead of inside the route function.
    traces = get_recent_traces(db, limit=limit)
    return [TraceListResponse.model_validate(trace) for trace in traces]


def get_trace_detail_controller(db: Session, trace_id: str) -> TraceDetailResponse:
    trace, spans, evaluations, tool_calls = get_trace_detail(db, trace_id)

    if trace is None:
        # Once the service says the trace is missing, the controller owns the
        # job of turning that into a 404 API response.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trace not found",
        )

    # The detail response reuses the list response shape and then adds the
    # related spans and evaluations needed by the trace details page.
    trace_response = TraceListResponse.model_validate(trace)

    return TraceDetailResponse(
        **trace_response.model_dump(),
        spans=spans,
        evaluations=evaluations,
        tool_calls=tool_calls,
    )
