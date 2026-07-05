from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import list_agents_with_traces
from app.schemas import AgentSummaryResponse

# This service turns raw agent + trace data into the summary view
# returned by the Agents page.


def get_agents_summary(db: Session) -> list[AgentSummaryResponse]:
    agents = list_agents_with_traces(db)

    return [_build_agent_summary(agent) for agent in agents]


def _build_agent_summary(agent) -> AgentSummaryResponse:
    # Sorting traces here lets the summary consistently use the latest run
    # for "last seen" details without pushing that decision into the UI.
    traces = sorted(
        agent.traces,
        key=lambda trace: trace.started_at,
        reverse=True,
    )

    trace_count = len(traces)
    successful_traces = sum(1 for trace in traces if trace.status == "success")
    success_rate = (successful_traces / trace_count) * 100 if trace_count > 0 else 0

    # Average latency should ignore traces that never recorded a duration.
    traces_with_latency = [trace for trace in traces if trace.latency_ms is not None]
    average_latency_ms = (
        sum(trace.latency_ms or 0 for trace in traces_with_latency)
        / len(traces_with_latency)
        if traces_with_latency
        else None
    )

    latest_trace = traces[0] if traces else None

    # Token and cost totals are aggregated here so the page gets one ready-made
    # summary object instead of recomputing metrics in multiple places.
    total_tokens = sum(trace.total_tokens or 0 for trace in traces)
    total_cost = sum(Decimal(trace.total_cost or 0) for trace in traces)

    return AgentSummaryResponse(
        agent_id=agent.id,
        name=agent.name,
        environment=agent.environment,
        trace_count=trace_count,
        success_rate=success_rate,
        average_latency_ms=average_latency_ms,
        last_trace_started_at=latest_trace.started_at if latest_trace else None,
        last_trace_status=latest_trace.status if latest_trace else None,
        total_tokens=total_tokens,
        total_cost=total_cost,
    )
