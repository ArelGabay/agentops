import pytest
import agentops.config as agentops_config

from agentops import (
    AgentOpsStatusAdapterError,
    adapt_provider_status,
    extract_provider_status,
    configure,
    get_current_trace_id,
    observe_agent,
)
from agentops.trackers import SpanTracker, TraceTracker


class RecordingClient:
    def __init__(self) -> None:
        self.traces: list[dict[str, object]] = []
        self.spans: list[dict[str, object]] = []

    def create_trace(self, **payload: object) -> dict[str, object]:
        self.traces.append(payload)
        return {"id": "trace-test"}

    def update_trace(self, trace_id: str, **payload: object) -> dict[str, object]:
        updated_payload = {"id": trace_id, **payload}
        self.traces.append(updated_payload)
        return updated_payload

    def create_span(self, **payload: object) -> dict[str, object]:
        self.spans.append(payload)
        return {"id": "span-test"}


def reset_agentops_config() -> None:
    agentops_config._default_client = None


def test_adapt_openai_statuses() -> None:
    assert adapt_provider_status("openai", "completed") == {
        "status": "success",
        "raw_status": "completed",
    }
    assert adapt_provider_status("openai", "failed") == {
        "status": "error",
        "raw_status": "failed",
    }
    assert adapt_provider_status("openai", "in_progress") == {
        "status": "in-progress",
        "raw_status": "in_progress",
    }
    assert adapt_provider_status("openai", "queued") == {
        "status": "in-progress",
        "raw_status": "queued",
    }
    assert adapt_provider_status("openai", "cancelled") == {
        "status": "canceled",
        "raw_status": "cancelled",
    }


def test_adapt_anthropic_statuses() -> None:
    assert adapt_provider_status("anthropic", "end_turn") == {
        "status": "success",
        "raw_status": "end_turn",
    }
    assert adapt_provider_status("anthropic", "max_tokens") == {
        "status": "success",
        "raw_status": "max_tokens",
    }
    assert adapt_provider_status("anthropic", "stop_sequence") == {
        "status": "success",
        "raw_status": "stop_sequence",
    }
    assert adapt_provider_status("anthropic", "tool_use") == {
        "status": "success",
        "raw_status": "tool_use",
    }
    assert adapt_provider_status("anthropic", "error") == {
        "status": "error",
        "raw_status": "error",
    }
    assert adapt_provider_status("anthropic", "cancelled") == {
        "status": "canceled",
        "raw_status": "cancelled",
    }


def test_adapt_gemini_statuses() -> None:
    assert adapt_provider_status("gemini", "completed") == {
        "status": "success",
        "raw_status": "completed",
    }
    assert adapt_provider_status("gemini", "stop") == {
        "status": "success",
        "raw_status": "stop",
    }
    assert adapt_provider_status("gemini", "failed") == {
        "status": "error",
        "raw_status": "failed",
    }
    assert adapt_provider_status("gemini", "running") == {
        "status": "in-progress",
        "raw_status": "running",
    }
    assert adapt_provider_status("gemini", "queued") == {
        "status": "in-progress",
        "raw_status": "queued",
    }
    assert adapt_provider_status("gemini", "pending") == {
        "status": "in-progress",
        "raw_status": "pending",
    }
    assert adapt_provider_status("gemini", "cancelled") == {
        "status": "canceled",
        "raw_status": "cancelled",
    }


def test_adapt_provider_status_is_case_insensitive_for_provider_and_status() -> None:
    assert adapt_provider_status("OpenAI", "Completed") == {
        "status": "success",
        "raw_status": "Completed",
    }


def test_adapt_provider_status_raises_for_unknown_provider() -> None:
    with pytest.raises(AgentOpsStatusAdapterError) as error:
        adapt_provider_status("mistral", "completed")

    assert "Unsupported provider" in str(error.value)


def test_adapt_provider_status_raises_for_unknown_status() -> None:
    with pytest.raises(AgentOpsStatusAdapterError) as error:
        adapt_provider_status("openai", "waiting")

    assert "Unsupported status" in str(error.value)


def test_trace_tracker_prioritizes_runtime_error_over_provider_mapping() -> None:
    client = RecordingClient()
    tracker = TraceTracker(
        client,
        agent_id="agent-test",
        provider="openai",
        raw_status="completed",
    )

    tracker.__enter__()
    tracker.__exit__(RuntimeError, RuntimeError("boom"), None)

    assert client.traces[0]["status"] == "in-progress"
    assert client.traces[0]["provider"] == "openai"
    assert client.traces[0]["raw_status"] == "completed"
    assert client.traces[1]["status"] == "error"
    assert client.traces[1]["raw_status"] == "completed"


def test_span_tracker_prioritizes_runtime_error_over_provider_mapping() -> None:
    client = RecordingClient()
    tracker = SpanTracker(
        client,
        trace_id="trace-test",
        name="llm-call",
        span_type="llm",
        provider="openai",
        raw_status="completed",
    )

    tracker.__enter__()
    tracker.__exit__(RuntimeError, RuntimeError("boom"), None)

    assert client.spans[0]["status"] == "error"
    assert client.spans[0]["raw_status"] == "completed"


def test_trace_tracker_creates_trace_on_enter_and_updates_on_exit() -> None:
    client = RecordingClient()

    with TraceTracker(
        client,
        agent_id="agent-test",
        provider="openai",
        raw_status="completed",
    ) as trace:
        assert trace.id == "trace-test"

    assert len(client.traces) == 2
    assert client.traces[0]["status"] == "in-progress"
    assert client.traces[0]["provider"] == "openai"
    assert client.traces[0]["raw_status"] == "completed"
    assert client.traces[1]["status"] == "success"
    assert client.traces[1]["raw_status"] == "completed"


def test_span_tracker_can_use_trace_id_while_trace_is_open() -> None:
    client = RecordingClient()

    with TraceTracker(
        client,
        agent_id="agent-test",
        provider="openai",
        raw_status="completed",
    ) as trace:
        with SpanTracker(
            client,
            trace_id=trace.id or "",
            name="llm-call",
            span_type="llm",
            provider="openai",
            raw_status="completed",
        ):
            pass

    assert len(client.spans) == 1
    assert client.spans[0]["trace_id"] == "trace-test"
    assert client.spans[0]["provider"] == "openai"
    assert client.spans[0]["status"] == "success"
    assert client.spans[0]["raw_status"] == "completed"


def test_observe_agent_raises_when_sdk_is_not_configured() -> None:
    reset_agentops_config()

    @observe_agent(agent_id="agent-test")
    def run_agent(question: str) -> str:
        return "done"

    with pytest.raises(RuntimeError) as error:
        run_agent("hello")

    assert "AgentOps is not configured" in str(error.value)


def test_configure_returns_a_client() -> None:
    reset_agentops_config()

    client = configure(base_url="http://127.0.0.1:8000")

    assert client.base_url == "http://127.0.0.1:8000"


def test_observe_agent_creates_and_updates_a_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    @observe_agent(agent_id="agent-test")
    def run_agent(question: str) -> str:
        return "final answer"

    result = run_agent("hello")

    assert result == "final answer"
    assert len(recording_client.traces) == 2
    assert recording_client.traces[0]["status"] == "in-progress"
    assert recording_client.traces[0]["input_text"] == "args=('hello',)"
    assert recording_client.traces[1]["status"] == "success"
    assert recording_client.traces[1]["output_text"] == "final answer"


def test_observe_agent_marks_trace_as_error_when_user_code_fails() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    @observe_agent(agent_id="agent-test")
    def run_agent(question: str) -> str:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError) as error:
        run_agent("hello")

    assert "boom" in str(error.value)
    assert len(recording_client.traces) == 2
    assert recording_client.traces[0]["status"] == "in-progress"
    assert recording_client.traces[1]["status"] == "error"


def test_get_current_trace_id_raises_outside_an_observed_run() -> None:
    reset_agentops_config()

    with pytest.raises(RuntimeError) as error:
        get_current_trace_id()

    assert "No active AgentOps trace" in str(error.value)


def test_get_current_trace_id_returns_live_trace_id_inside_decorated_function() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    @observe_agent(agent_id="agent-test")
    def run_agent(question: str) -> str:
        return get_current_trace_id()

    trace_id = run_agent("hello")

    assert trace_id == "trace-test"


def test_extract_provider_status_routes_openai() -> None:
    assert extract_provider_status("openai", {"raw_status": "completed"}) == {
        "raw_status": "completed",
    }


def test_extract_provider_status_routes_anthropic() -> None:
    assert extract_provider_status("anthropic", {"raw_status": "end_turn"}) == {
        "raw_status": "end_turn",
    }


def test_extract_provider_status_routes_gemini() -> None:
    assert extract_provider_status("gemini", {"raw_status": "queued"}) == {
        "raw_status": "queued",
    }


def test_extract_provider_status_raises_for_unknown_provider() -> None:
    with pytest.raises(ValueError) as error:
        extract_provider_status("mistral", {"raw_status": "completed"})

    assert "Unsupported provider" in str(error.value)
