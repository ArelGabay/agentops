from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Agent, Span, ToolCall, Trace


STARTED_AT_DATETIME = datetime.now(UTC) - timedelta(days=1)
STARTED_AT = STARTED_AT_DATETIME.isoformat()


def seed_agent(db_session: Session, agent_id: str = "agent-test") -> Agent:
    agent = Agent(
        id=agent_id,
        name="Test Agent",
        environment="test",
    )
    db_session.add(agent)
    db_session.commit()
    return agent


def seed_trace(
    db_session: Session,
    trace_id: str = "trace-test",
    agent_id: str = "agent-test",
) -> Trace:
    seed_agent(db_session, agent_id=agent_id)

    trace = Trace(
        id=trace_id,
        agent_id=agent_id,
        status="success",
        started_at=STARTED_AT_DATETIME,
    )
    db_session.add(trace)
    db_session.commit()
    return trace


def test_create_trace_returns_201_when_agent_exists(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_agent(db_session)

    response = client.post(
        "/traces",
        json={
            "agent_id": "agent-test",
            "provider": "openai",
            "status": "success",
            "started_at": STARTED_AT,
            "latency_ms": 1200,
            "total_tokens": 500,
            "total_cost": "0.05",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["agent_id"] == "agent-test"
    assert data["provider"] == "openai"
    assert data["status"] == "success"
    assert data["latency_ms"] == 1200
    assert data["total_tokens"] == 500
    assert data["total_cost"] == "0.0500"


def test_create_trace_normalizes_status_variants(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_agent(db_session)

    response = client.post(
        "/traces",
        json={
            "agent_id": "agent-test",
            "status": "In Progress",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "in-progress"
    assert data["raw_status"] == "In Progress"

    created_trace = db_session.query(Trace).filter(Trace.id == data["id"]).one()
    assert created_trace.status == "in-progress"
    assert created_trace.raw_status == "In Progress"


def test_create_trace_maps_pending_to_in_progress(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_agent(db_session)

    response = client.post(
        "/traces",
        json={
            "agent_id": "agent-test",
            "status": "pending",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "in-progress"
    assert data["raw_status"] == "pending"

    created_trace = db_session.query(Trace).filter(Trace.id == data["id"]).one()
    assert created_trace.status == "in-progress"
    assert created_trace.raw_status == "pending"


def test_update_trace_finalizes_existing_trace(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_agent(db_session)

    create_response = client.post(
        "/traces",
        json={
            "agent_id": "agent-test",
            "status": "in-progress",
            "started_at": STARTED_AT,
        },
    )

    assert create_response.status_code == 201
    created_trace = create_response.json()

    update_response = client.patch(
        f"/traces/{created_trace['id']}",
        json={
            "provider": "openai",
            "status": "success",
            "raw_status": "completed",
            "output_text": "Final answer",
            "latency_ms": 420,
            "ended_at": STARTED_AT,
        },
    )

    assert update_response.status_code == 200
    updated_trace = update_response.json()
    assert updated_trace["id"] == created_trace["id"]
    assert updated_trace["provider"] == "openai"
    assert updated_trace["status"] == "success"
    assert updated_trace["raw_status"] == "completed"
    assert updated_trace["output_text"] == "Final answer"
    assert updated_trace["latency_ms"] == 420
    assert datetime.fromisoformat(updated_trace["ended_at"]) == STARTED_AT_DATETIME.replace(
    tzinfo=None,
    )

    stored_trace = db_session.query(Trace).filter(Trace.id == created_trace["id"]).one()
    assert stored_trace.provider == "openai"
    assert stored_trace.status == "success"
    assert stored_trace.raw_status == "completed"
    assert stored_trace.output_text == "Final answer"
    assert stored_trace.latency_ms == 420


def test_create_trace_returns_422_for_unknown_status(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_agent(db_session)

    response = client.post(
        "/traces",
        json={
            "agent_id": "agent-test",
            "status": "waiting-on-provider",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 422


def test_create_trace_returns_404_when_agent_is_missing(
    client: TestClient,
) -> None:
    response = client.post(
        "/traces",
        json={
            "agent_id": "missing-agent",
            "status": "success",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Agent not found"}


def test_create_span_returns_201_when_trace_exists(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/spans",
        json={
            "trace_id": "trace-test",
            "name": "Test Span",
            "span_type": "chain",
            "provider": "openai",
            "status": "success",
            "started_at": STARTED_AT,
            "latency_ms": 250,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["trace_id"] == "trace-test"
    assert data["name"] == "Test Span"
    assert data["span_type"] == "chain"
    assert data["provider"] == "openai"
    assert data["status"] == "success"
    assert data["latency_ms"] == 250


def test_create_span_normalizes_status_variants(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/spans",
        json={
            "trace_id": "trace-test",
            "name": "Test Span",
            "span_type": "chain",
            "status": "in_progress",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "in-progress"
    assert data["raw_status"] == "in_progress"

    created_span = db_session.query(Span).filter(Span.id == data["id"]).one()
    assert created_span.status == "in-progress"
    assert created_span.raw_status == "in_progress"


def test_create_span_maps_cancelled_to_canceled(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/spans",
        json={
            "trace_id": "trace-test",
            "name": "Test Span",
            "span_type": "chain",
            "status": "cancelled",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "canceled"
    assert data["raw_status"] == "cancelled"

    created_span = db_session.query(Span).filter(Span.id == data["id"]).one()
    assert created_span.status == "canceled"
    assert created_span.raw_status == "cancelled"


def test_create_span_returns_422_for_unknown_status(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/spans",
        json={
            "trace_id": "trace-test",
            "name": "Test Span",
            "span_type": "chain",
            "status": "waiting-on-provider",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 422


def test_create_span_returns_404_when_trace_is_missing(
    client: TestClient,
) -> None:
    response = client.post(
        "/spans",
        json={
            "trace_id": "missing-trace",
            "name": "Test Span",
            "span_type": "chain",
            "status": "success",
            "started_at": STARTED_AT,
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Trace not found"}


def test_create_tool_call_returns_201_when_trace_exists(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/tool-calls",
        json={
            "trace_id": "trace-test",
            "tool_name": "get_weather",
            "tool_call_source": "observed",
            "status": "success",
            "input_payload": '{"city":"Tel Aviv"}',
            "output_payload": '{"temperature":31}',
            "latency_ms": 220,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["trace_id"] == "trace-test"
    assert data["tool_name"] == "get_weather"
    assert data["tool_call_source"] == "observed"
    assert data["status"] == "success"
    assert data["input_payload"] == '{"city":"Tel Aviv"}'
    assert data["output_payload"] == '{"temperature":31}'
    assert data["latency_ms"] == 220

    created_tool_call = (
        db_session.query(ToolCall)
        .filter(ToolCall.id == data["id"])
        .one()
    )
    assert created_tool_call.trace_id == "trace-test"
    assert created_tool_call.tool_name == "get_weather"
    assert created_tool_call.tool_call_source == "observed"
    assert created_tool_call.status == "success"


def test_get_trace_detail_returns_tool_calls(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    tool_call = ToolCall(
        trace_id="trace-test",
        tool_name="get_weather",
        tool_call_source="provider_declared",
        status="success",
        input_payload='{"city":"Tel Aviv"}',
        output_payload='{"temperature":31}',
        latency_ms=220,
    )
    db_session.add(tool_call)
    db_session.commit()

    response = client.get("/traces/trace-test")

    assert response.status_code == 200
    data = response.json()
    assert "tool_calls" in data
    assert len(data["tool_calls"]) == 1
    assert data["tool_calls"][0]["tool_name"] == "get_weather"
    assert data["tool_calls"][0]["tool_call_source"] == "provider_declared"
    assert data["tool_calls"][0]["status"] == "success"
    assert data["tool_calls"][0]["input_payload"] == '{"city":"Tel Aviv"}'
    assert data["tool_calls"][0]["output_payload"] == '{"temperature":31}'
    assert data["tool_calls"][0]["latency_ms"] == 220


def test_create_evaluation_returns_201_when_trace_exists(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/evaluations",
        json={
            "trace_id": "trace-test",
            "evaluator_name": "quality",
            "score": 90,
            "result": "pass",
            "hallucination_score": 5,
            "feedback": "Looks good.",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["trace_id"] == "trace-test"
    assert data["evaluator_name"] == "quality"
    assert data["score"] == "90.00"
    assert data["result"] == "pass"
    assert data["hallucination_score"] == "5.00"
    assert data["feedback"] == "Looks good."


def test_create_evaluation_normalizes_result_variants(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/evaluations",
        json={
            "trace_id": "trace-test",
            "evaluator_name": "quality",
            "score": 90,
            "result": "FAIL",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["result"] == "fail"


def test_create_evaluation_returns_422_for_unknown_result(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_trace(db_session)

    response = client.post(
        "/evaluations",
        json={
            "trace_id": "trace-test",
            "evaluator_name": "quality",
            "score": 90,
            "result": "good",
        },
    )

    assert response.status_code == 422


def test_create_evaluation_returns_404_when_trace_is_missing(
    client: TestClient,
) -> None:
    response = client.post(
        "/evaluations",
        json={
            "trace_id": "missing-trace",
            "evaluator_name": "quality",
            "score": 90,
            "result": "pass",
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Trace not found"}
