from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models import Agent, Evaluation, Span, Trace
from app.repositories import (
    create_demo_agents,
    create_demo_evaluations,
    create_demo_spans,
    create_demo_traces,
    delete_demo_data,
    get_demo_data_counts,
)

from app.services.errors import DemoSeedResetRequiredError

# This service owns the demo data rules used by the local seed script.
# It decides when to refuse, preview, reset, or create demo rows.


DEMO_AGENT_IDS = [
    "agent-demo-1",
    "agent-support",
    "agent-research",
    "agent-code",
    "agent-data",
]

DEMO_TRACE_COUNT = 48

AGENT_SEQUENCE = [
    "agent-support",
    "agent-research",
    "agent-data",
    "agent-demo-1",
    "agent-code",
]

STATUS_SEQUENCE = [
    "success",
    "success",
    "error",
    "success",
    "timeout",
    "success",
    "canceled",
    "in-progress",
]

AGENT_SLUGS = {
    "agent-demo-1": "content",
    "agent-support": "support",
    "agent-research": "research",
    "agent-code": "code",
    "agent-data": "data",
}

AGENT_PROVIDERS = {
    "agent-demo-1": "openai",
    "agent-support": "openai",
    "agent-research": "anthropic",
    "agent-code": "openai",
    "agent-data": "gemini",
}


@dataclass(frozen=True)
class DemoSeedSummary:
    agents: int
    traces: int
    spans: int
    evaluations: int
    existing_agents: int
    existing_traces: int
    existing_spans: int
    existing_evaluations: int
    found_existing_data: bool
    reset_performed: bool
    dry_run: bool


def seed_demo_data(
    db: Session,
    *,
    reset: bool = False,
    dry_run: bool = False,
    trace_limit: int | None = None,
    base_time: datetime | None = None,
) -> DemoSeedSummary:
    now = base_time or datetime.now(UTC)

    # The service checks for known demo rows first so rerunning the command
    # does not silently overwrite local data.
    existing = get_demo_data_counts(db, DEMO_AGENT_IDS)
    found_existing_data = any(
        [
            existing.agents,
            existing.traces,
            existing.spans,
            existing.evaluations,
        ]
    )

    if found_existing_data and not reset:
        raise DemoSeedResetRequiredError(
            "Demo data already exists. Rerun with --reset to replace it."
        )

    agents = _build_agents()
    traces = _build_traces(now)
    spans = _build_spans(now)
    evaluations = _build_evaluations(now)

    # trace_limit trims the dataset consistently so traces, spans, and
    # evaluations always stay in sync for smaller demo runs.
    if trace_limit is not None:
        traces = traces[:trace_limit]
        trace_ids = {trace.id for trace in traces}
        spans = [span for span in spans if span.trace_id in trace_ids]
        evaluations = [
            evaluation
            for evaluation in evaluations
            if evaluation.trace_id in trace_ids
        ]

    # Dry run returns the exact planned counts without touching the database.
    if dry_run:
        return DemoSeedSummary(
            agents=len(agents),
            traces=len(traces),
            spans=len(spans),
            evaluations=len(evaluations),
            existing_agents=existing.agents,
            existing_traces=existing.traces,
            existing_spans=existing.spans,
            existing_evaluations=existing.evaluations,
            found_existing_data=found_existing_data,
            reset_performed=False,
            dry_run=True,
        )

    # Reset only removes the known demo data boundary, not unrelated rows.
    if found_existing_data and reset:
        delete_demo_data(db, DEMO_AGENT_IDS)

    create_demo_agents(db, agents)
    create_demo_traces(db, traces)
    create_demo_spans(db, spans)
    create_demo_evaluations(db, evaluations)

    return DemoSeedSummary(
        agents=len(agents),
        traces=len(traces),
        spans=len(spans),
        evaluations=len(evaluations),
        existing_agents=existing.agents,
        existing_traces=existing.traces,
        existing_spans=existing.spans,
        existing_evaluations=existing.evaluations,
        found_existing_data=found_existing_data,
        reset_performed=found_existing_data and reset,
        dry_run=False,
    )


def _build_agents() -> list[Agent]:
    return [
        Agent(id="agent-demo-1", name="Demo Support Agent", environment="development"),
        Agent(id="agent-support", name="Customer Support Agent", environment="production"),
        Agent(id="agent-research", name="Research Assistant", environment="production"),
        Agent(id="agent-code", name="Code Assistant", environment="staging"),
        Agent(id="agent-data", name="Data Analyst Agent", environment="production"),
    ]


def _build_traces(now: datetime) -> list[Trace]:
    traces: list[Trace] = []
    agent_counts = {agent_id: 0 for agent_id in DEMO_AGENT_IDS}

    # A deterministic generator gives the demo enough depth for charts while
    # keeping IDs and counts stable for screenshots and tests.
    for index in range(DEMO_TRACE_COUNT):
        agent_id = AGENT_SEQUENCE[index % len(AGENT_SEQUENCE)]
        agent_counts[agent_id] += 1

        provider = AGENT_PROVIDERS[agent_id]
        status = STATUS_SEQUENCE[index % len(STATUS_SEQUENCE)]
        raw_status = _raw_status_for(provider, status)
        trace_id = (
            f"trace-demo-{AGENT_SLUGS[agent_id]}-{agent_counts[agent_id]:03d}"
        )
        hours_ago = _hours_ago_for(index)
        latency_ms = _latency_for(index, status)
        tokens = _tokens_for(index, status)
        cost = _cost_for(tokens)

        started_at = now - timedelta(hours=hours_ago)
        ended_at = (
            started_at + timedelta(milliseconds=latency_ms)
            if latency_ms is not None
            else None
        )

        traces.append(
            Trace(
                id=trace_id,
                agent_id=agent_id,
                provider=provider,
                status=status,
                raw_status=raw_status,
                input_text=_trace_input(agent_id),
                output_text=_trace_output(status),
                latency_ms=latency_ms,
                total_tokens=tokens,
                total_cost=cost,
                started_at=started_at,
                ended_at=ended_at,
            )
        )

    return traces


def _build_spans(now: datetime) -> list[Span]:
    spans: list[Span] = []
    trace_ids = [trace.id for trace in _build_traces(now)]

    # Span timestamps are anchored to each demo trace window so the trace detail
    # page shows a believable execution timeline.
    for index, trace_id in enumerate(trace_ids):
        started_at = now - timedelta(hours=_hours_ago_for(index))
        provider = _provider_for_trace(trace_id)
        status = STATUS_SEQUENCE[index % len(STATUS_SEQUENCE)]
        llm_status = "error" if status == "error" else "success"

        spans.extend(
            [
                Span(
                    id=f"{trace_id}-span-input",
                    trace_id=trace_id,
                    name="User Request",
                    span_type="input",
                    status="success",
                    input_text="User request received",
                    output_text="Request normalized",
                    latency_ms=120,
                    started_at=started_at,
                    ended_at=started_at + timedelta(milliseconds=120),
                ),
                Span(
                    id=f"{trace_id}-span-llm",
                    trace_id=trace_id,
                    name="LLM Response",
                    span_type="llm",
                    provider=provider,
                    status=llm_status,
                    raw_status=_raw_status_for(provider, llm_status),
                    input_text="Generate agent response",
                    output_text=(
                        "Agent response failed"
                        if llm_status == "error"
                        else "Agent response generated"
                    ),
                    latency_ms=720 + index * 35,
                    started_at=started_at + timedelta(milliseconds=140),
                    ended_at=started_at + timedelta(milliseconds=860 + index * 35),
                ),
            ]
        )

        if index % 2 == 0:
            spans.append(
                Span(
                    id=f"{trace_id}-span-tool",
                    trace_id=trace_id,
                    name="Tool Lookup",
                    span_type="tool",
                    status="success",
                    input_text="Lookup supporting context",
                    output_text="Context returned",
                    latency_ms=420,
                    started_at=started_at + timedelta(milliseconds=900),
                    ended_at=started_at + timedelta(milliseconds=1320),
                )
            )

        if index % 3 == 0:
            spans.append(
                Span(
                    id=f"{trace_id}-span-retrieval",
                    trace_id=trace_id,
                    name="Context Retrieval",
                    span_type="retrieval",
                    status="success",
                    input_text="Fetch relevant memory and documents",
                    output_text="Retrieved ranked context snippets",
                    latency_ms=280 + index * 8,
                    started_at=started_at + timedelta(milliseconds=1340),
                    ended_at=started_at + timedelta(milliseconds=1620 + index * 8),
                )
            )

        if index % 4 == 0:
            spans.append(
                Span(
                    id=f"{trace_id}-span-evaluation",
                    trace_id=trace_id,
                    name="Safety Check",
                    span_type="evaluation",
                    status="success",
                    input_text="Run lightweight policy and quality checks",
                    output_text="Checks completed",
                    latency_ms=180 + index * 5,
                    started_at=started_at + timedelta(milliseconds=1660),
                    ended_at=started_at + timedelta(milliseconds=1840 + index * 5),
                )
            )

    return spans


def _build_evaluations(now: datetime) -> list[Evaluation]:
    evaluations: list[Evaluation] = []
    evaluator_names = [
        "Answer Quality",
        "Groundedness",
        "Tool Use Review",
        "Safety Review",
    ]

    # Evaluate every other trace so the evaluations page has volume without
    # making every trace look identical.
    for index, trace in enumerate(_build_traces(now)):
        if index % 2 != 0:
            continue

        score = Decimal(str(94 - (index % 12) * 4))
        result = "pass" if score >= Decimal("70") else "fail"
        hallucination_score = Decimal(str(3 + (index % 8) * 2))

        evaluations.append(
            Evaluation(
                trace_id=trace.id,
                evaluator_name=evaluator_names[index % len(evaluator_names)],
                score=score,
                result=result,
                hallucination_score=hallucination_score,
                feedback=f"Demo evaluation for {trace.id}.",
                created_at=now - timedelta(minutes=index * 9),
            )
        )

    return evaluations


def _provider_for_trace(trace_id: str) -> str:
    if "research" in trace_id:
        return "anthropic"

    if "data" in trace_id:
        return "gemini"

    return "openai"


def _raw_status_for(provider: str, status: str) -> str:
    raw_statuses = {
        "openai": {
            "success": "completed",
            "error": "failed",
            "timeout": "timeout",
            "canceled": "cancelled",
            "in-progress": "queued",
        },
        "anthropic": {
            "success": "end_turn",
            "error": "error",
            "timeout": "max_tokens",
            "canceled": "cancelled",
            "in-progress": "tool_use",
        },
        "gemini": {
            "success": "stop",
            "error": "failed",
            "timeout": "max_tokens",
            "canceled": "cancelled",
            "in-progress": "pending",
        },
    }

    return raw_statuses[provider][status]


def _latency_for(index: int, status: str) -> int | None:
    if status in {"canceled", "in-progress"}:
        return None

    if status == "timeout":
        return 10000

    return 650 + (index % 11) * 210


def _hours_ago_for(index: int) -> int:
    if index < 18:
        return 6 + index * 9

    if index < 36:
        return 168 + (index - 18) * 28

    return 720 + (index - 36) * 96


def _tokens_for(index: int, status: str) -> int | None:
    if status in {"canceled", "in-progress"}:
        return None

    return 780 + (index % 13) * 315


def _cost_for(tokens: int | None) -> Decimal | None:
    if tokens is None:
        return None

    return (Decimal(tokens) * Decimal("0.00003")).quantize(Decimal("0.0001"))


def _trace_input(agent_id: str) -> str:
    return f"Demo request handled by {agent_id}."


def _trace_output(status: str) -> str | None:
    if status == "success":
        return "Demo agent completed the request successfully."

    if status == "error":
        return "Demo agent failed while processing the request."

    if status == "timeout":
        return "Demo agent timed out before completing the request."

    return None
