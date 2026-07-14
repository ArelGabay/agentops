import pytest
import agentops.config as agentops_config

from agentops import (
    AgentOpsStatusAdapterError,
    adapt_provider_status,
    extract_provider_status,
    configure,
    get_current_trace_id,
    observe_agent,
    observe_tool,
    wrap_anthropic,
    wrap_gemini,
    wrap_openai,
)
from agentops.trackers import SpanTracker, TraceTracker


class RecordingClient:
    def __init__(self) -> None:
        self.traces: list[dict[str, object]] = []
        self.spans: list[dict[str, object]] = []
        self.tool_calls: list[dict[str, object]] = []

    def create_trace(self, **payload: object) -> dict[str, object]:
        self.traces.append(payload)
        return {"id": "trace-test"}

    def update_trace(self, trace_id: str, **payload: object) -> dict[str, object]:
        updated_payload = {"id": trace_id, **payload}
        self.traces.append(updated_payload)
        return updated_payload

    def create_span(self, **payload: object) -> dict[str, object]:
        created_payload = {"id": "span-test", **payload}
        self.spans.append(created_payload)
        return created_payload

    def update_span(self, span_id: str, **payload: object) -> dict[str, object]:
        for index, span in enumerate(self.spans):
            if span.get("id") == span_id:
                updated_payload = {**span, **payload, "id": span_id}
                self.spans[index] = updated_payload
                return updated_payload

        updated_payload = {"id": span_id, **payload}
        self.spans.append(updated_payload)
        return updated_payload
    
    def create_tool_call(self, **payload: object) -> dict[str, object]:
        self.tool_calls.append(payload)
        return {"id": "tool-call-test"}


def reset_agentops_config() -> None:
    agentops_config._default_client = None


class FakeOpenAIUsage:
    def __init__(self, input_tokens: int, output_tokens: int) -> None:
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


class FakeOpenAIToolCall:
    def __init__(self, name: str, arguments: str) -> None:
        self.name = name
        self.arguments = arguments


class FakeOpenAIResponse:
    def __init__(
        self,
        *,
        status: str,
        output_text: str,
        input_tokens: int,
        output_tokens: int,
        model: str = "gpt-4.1-mini",
        tool_calls: list[FakeOpenAIToolCall] | None = None,
    ) -> None:
        self.status = status
        self.model = model
        self.output_text = output_text
        self.tool_calls = tool_calls or []
        self.usage = FakeOpenAIUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )


class FakeOpenAIResponsesAPI:
    def __init__(self, response: FakeOpenAIResponse) -> None:
        self.response = response
        self.calls: list[dict[str, object]] = []

    def create(self, **kwargs: object) -> FakeOpenAIResponse:
        self.calls.append(kwargs)
        return self.response


class FakeWrappedOpenAIClient:
    def __init__(self, response: FakeOpenAIResponse) -> None:
        self.responses = FakeOpenAIResponsesAPI(response)


class FakeAnthropicUsage:
    def __init__(self, input_tokens: int, output_tokens: int) -> None:
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


class FakeAnthropicContentBlock:
    def __init__(self, text: str) -> None:
        self.type = "text"
        self.text = text


class FakeAnthropicToolUseBlock:
    def __init__(self, name: str, input_payload: dict[str, object]) -> None:
        self.type = "tool_use"
        self.name = name
        self.input = input_payload


class FakeAnthropicResponse:
    def __init__(
        self,
        *,
        stop_reason: str,
        output_text: str,
        input_tokens: int,
        output_tokens: int,
        model: str = "claude-sonnet-5",
        tool_calls: list[FakeAnthropicToolUseBlock] | None = None,
    ) -> None:
        self.stop_reason = stop_reason
        self.model = model
        self.content = [FakeAnthropicContentBlock(output_text), *(tool_calls or [])]
        self.usage = FakeAnthropicUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )


class FakeAnthropicMessagesAPI:
    def __init__(self, response: FakeAnthropicResponse) -> None:
        self.response = response
        self.calls: list[dict[str, object]] = []

    def create(self, **kwargs: object) -> FakeAnthropicResponse:
        self.calls.append(kwargs)
        return self.response


class FakeWrappedAnthropicClient:
    def __init__(self, response: FakeAnthropicResponse) -> None:
        self.messages = FakeAnthropicMessagesAPI(response)


class FakeGeminiFunctionCall:
    def __init__(self, name: str, args: dict[str, object]) -> None:
        self.name = name
        self.args = args


class FakeGeminiPart:
    def __init__(self, function_call: FakeGeminiFunctionCall | None = None) -> None:
        self.function_call = function_call


class FakeGeminiContent:
    def __init__(self, function_calls: list[FakeGeminiFunctionCall]) -> None:
        self.parts = [FakeGeminiPart(function_call) for function_call in function_calls]


class FakeGeminiCandidate:
    def __init__(
        self,
        finish_reason: str,
        function_calls: list[FakeGeminiFunctionCall] | None = None,
    ) -> None:
        self.finish_reason = finish_reason
        self.content = FakeGeminiContent(function_calls or [])


class FakeGeminiUsage:
    def __init__(self, prompt_token_count: int, candidates_token_count: int) -> None:
        self.prompt_token_count = prompt_token_count
        self.candidates_token_count = candidates_token_count


class FakeGeminiResponse:
    def __init__(
        self,
        *,
        finish_reason: str,
        output_text: str,
        prompt_token_count: int,
        candidates_token_count: int,
        model_version: str = "gemini-2.5-flash",
        tool_calls: list[FakeGeminiFunctionCall] | None = None,
    ) -> None:
        self.candidates = [FakeGeminiCandidate(finish_reason, tool_calls)]
        self.text = output_text
        self.model_version = model_version
        self.usage_metadata = FakeGeminiUsage(
            prompt_token_count=prompt_token_count,
            candidates_token_count=candidates_token_count,
        )


class FakeGeminiModelsAPI:
    def __init__(self, response: FakeGeminiResponse) -> None:
        self.response = response
        self.calls: list[dict[str, object]] = []

    def generate_content(self, **kwargs: object) -> FakeGeminiResponse:
        self.calls.append(kwargs)
        return self.response


class FakeWrappedGeminiClient:
    def __init__(self, response: FakeGeminiResponse) -> None:
        self.models = FakeGeminiModelsAPI(response)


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


def test_observe_tool_creates_tool_call_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    @observe_tool(name="get_weather")
    def get_weather(city: str) -> str:
        return "31C and sunny"

    @observe_agent(agent_id="agent-test")
    def run_agent() -> str:
        return get_weather("Tel Aviv")

    result = run_agent()

    assert result == "31C and sunny"
    assert len(recording_client.tool_calls) == 1
    assert recording_client.tool_calls[0]["trace_id"] == "trace-test"
    assert recording_client.tool_calls[0]["span_id"] is None
    assert recording_client.tool_calls[0]["tool_name"] == "get_weather"
    assert recording_client.tool_calls[0]["tool_call_source"] == "observed"
    assert recording_client.tool_calls[0]["status"] == "success"
    assert recording_client.tool_calls[0]["input_payload"] == "args=('Tel Aviv',)"
    assert recording_client.tool_calls[0]["output_payload"] == "31C and sunny"
    assert isinstance(recording_client.tool_calls[0]["latency_ms"], int)


def test_observe_tool_marks_tool_call_as_error_when_tool_fails() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    @observe_tool(name="get_weather")
    def get_weather(city: str) -> str:
        raise RuntimeError("weather api failed")

    @observe_agent(agent_id="agent-test")
    def run_agent() -> str:
        return get_weather("Tel Aviv")

    with pytest.raises(RuntimeError) as error:
        run_agent()

    assert "weather api failed" in str(error.value)
    assert len(recording_client.tool_calls) == 1
    assert recording_client.tool_calls[0]["trace_id"] == "trace-test"
    assert recording_client.tool_calls[0]["span_id"] is None
    assert recording_client.tool_calls[0]["tool_name"] == "get_weather"
    assert recording_client.tool_calls[0]["tool_call_source"] == "observed"
    assert recording_client.tool_calls[0]["status"] == "error"
    assert recording_client.tool_calls[0]["input_payload"] == "args=('Tel Aviv',)"
    assert recording_client.tool_calls[0]["output_payload"] == "weather api failed"
    assert isinstance(recording_client.tool_calls[0]["latency_ms"], int)


def test_observe_agent_auto_captures_openai_response_fields() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    @observe_agent(
        agent_id="agent-test",
        provider="openai",
        response_arg="response",
    )
    def run_agent(question: str) -> FakeOpenAIResponse:
        response = FakeOpenAIResponse(
            status="completed",
            output_text="final answer",
            input_tokens=120,
            output_tokens=80,
        )
        return response

    result = run_agent("hello")

    assert isinstance(result, FakeOpenAIResponse)
    assert len(recording_client.traces) == 2
    assert recording_client.traces[0]["status"] == "in-progress"
    assert recording_client.traces[0]["provider"] == "openai"
    assert recording_client.traces[1]["status"] == "success"
    assert recording_client.traces[1]["provider"] == "openai"
    assert recording_client.traces[1]["raw_status"] == "completed"
    assert recording_client.traces[1]["output_text"] == "final answer"
    assert recording_client.traces[1]["total_tokens"] == 200
    assert recording_client.traces[1]["total_cost"] == 0.0002


def test_wrap_openai_returns_response_without_active_trace() -> None:
    reset_agentops_config()

    response = FakeOpenAIResponse(
        status="completed",
        output_text="final answer",
        input_tokens=120,
        output_tokens=80,
    )
    client = FakeWrappedOpenAIClient(response)

    wrapped_client = wrap_openai(client)
    result = wrapped_client.responses.create(
        model="gpt-4.1-mini",
        input="hello",
    )

    assert result is response
    assert client.responses.calls == [
        {
            "model": "gpt-4.1-mini",
            "input": "hello",
        }
    ]


def test_wrap_openai_creates_span_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeOpenAIResponse(
        status="completed",
        output_text="final answer",
        input_tokens=120,
        output_tokens=80,
    )
    client = FakeWrappedOpenAIClient(response)
    wrapped_client = wrap_openai(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeOpenAIResponse:
        return wrapped_client.responses.create(
            model="gpt-4.1-mini",
            input="hello",
            agentops_span_name="plan-weather-answer",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert recording_client.spans[0]["name"] == "plan-weather-answer"
    assert recording_client.spans[0]["span_type"] == "llm"
    assert recording_client.spans[0]["provider"] == "openai"
    assert recording_client.spans[0]["raw_status"] == "completed"
    assert recording_client.spans[0]["output_text"] == "final answer"
    assert recording_client.spans[0]["total_tokens"] == 200
    assert recording_client.spans[0]["total_cost"] == 0.0002
    assert recording_client.spans[0]["status"] == "success"
    assert client.responses.calls == [
        {
            "model": "gpt-4.1-mini",
            "input": "hello",
        }
    ]


def test_observe_tool_runs_in_trace_before_provider_span_starts() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeOpenAIResponse(
        status="completed",
        output_text="final answer",
        input_tokens=120,
        output_tokens=80,
    )
    client = FakeWrappedOpenAIClient(response)
    wrapped_client = wrap_openai(client)

    @observe_tool(name="get_weather")
    def get_weather(city: str) -> str:
        return "31C and sunny"

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeOpenAIResponse:
        weather = get_weather("Tel Aviv")
        return wrapped_client.responses.create(
            model="gpt-4.1-mini",
            input=f"Use this weather data to answer the user: {weather}",
            agentops_span_name="call-weather-tool",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert len(recording_client.tool_calls) == 1
    assert recording_client.tool_calls[0]["trace_id"] == "trace-test"
    assert recording_client.tool_calls[0]["span_id"] is None
    assert recording_client.tool_calls[0]["tool_call_source"] == "observed"


def test_wrap_openai_creates_tool_calls_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeOpenAIResponse(
        status="completed",
        output_text="final answer",
        input_tokens=120,
        output_tokens=80,
        tool_calls=[
            FakeOpenAIToolCall(
                name="get_weather",
                arguments='{"city":"Tel Aviv"}',
            )
        ],
    )
    client = FakeWrappedOpenAIClient(response)
    wrapped_client = wrap_openai(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeOpenAIResponse:
        return wrapped_client.responses.create(
            model="gpt-4.1-mini",
            input="hello",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert len(recording_client.tool_calls) == 1
    assert recording_client.tool_calls[0]["trace_id"] == "trace-test"
    assert recording_client.tool_calls[0]["span_id"] == "span-test"
    assert recording_client.tool_calls[0]["tool_name"] == "get_weather"
    assert recording_client.tool_calls[0]["tool_call_source"] == "provider_declared"
    assert recording_client.tool_calls[0]["status"] == "success"
    assert (
        recording_client.tool_calls[0]["input_payload"]
        == '{"city":"Tel Aviv"}'
    )


def test_observe_agent_reads_provider_telemetry_from_wrapped_response() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeOpenAIResponse(
        status="completed",
        output_text="final answer",
        input_tokens=120,
        output_tokens=80,
    )
    client = FakeWrappedOpenAIClient(response)
    wrapped_client = wrap_openai(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeOpenAIResponse:
        return wrapped_client.responses.create(
            model="gpt-4.1-mini",
            input="hello",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.traces) == 2
    assert recording_client.traces[0]["status"] == "in-progress"
    assert recording_client.traces[1]["status"] == "success"
    assert recording_client.traces[1]["provider"] == "openai"
    assert recording_client.traces[1]["raw_status"] == "completed"
    assert recording_client.traces[1]["output_text"] == "final answer"
    assert recording_client.traces[1]["total_tokens"] == 200
    assert recording_client.traces[1]["total_cost"] == 0.0002


def test_wrap_anthropic_returns_response_without_active_trace() -> None:
    reset_agentops_config()

    response = FakeAnthropicResponse(
        stop_reason="end_turn",
        output_text="final answer",
        input_tokens=90,
        output_tokens=30,
    )
    client = FakeWrappedAnthropicClient(response)

    wrapped_client = wrap_anthropic(client)
    result = wrapped_client.messages.create(
        model="claude-sonnet-5",
        max_tokens=64,
        messages=[{"role": "user", "content": "hello"}],
    )

    assert result is response
    assert client.messages.calls == [
        {
            "model": "claude-sonnet-5",
            "max_tokens": 64,
            "messages": [{"role": "user", "content": "hello"}],
        }
    ]


def test_wrap_anthropic_creates_span_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeAnthropicResponse(
        stop_reason="end_turn",
        output_text="final answer",
        input_tokens=90,
        output_tokens=30,
    )
    client = FakeWrappedAnthropicClient(response)
    wrapped_client = wrap_anthropic(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeAnthropicResponse:
        return wrapped_client.messages.create(
            model="claude-sonnet-5",
            max_tokens=64,
            messages=[{"role": "user", "content": "hello"}],
            agentops_span_name="plan-weather-answer",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert recording_client.spans[0]["name"] == "plan-weather-answer"
    assert recording_client.spans[0]["span_type"] == "llm"
    assert recording_client.spans[0]["provider"] == "anthropic"
    assert recording_client.spans[0]["raw_status"] == "end_turn"
    assert recording_client.spans[0]["output_text"] == "final answer"
    assert recording_client.spans[0]["total_tokens"] == 120
    assert recording_client.spans[0]["total_cost"] == 0.0005
    assert recording_client.spans[0]["status"] == "success"
    assert client.messages.calls == [
        {
            "model": "claude-sonnet-5",
            "max_tokens": 64,
            "messages": [{"role": "user", "content": "hello"}],
        }
    ]


def test_wrap_anthropic_creates_tool_calls_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeAnthropicResponse(
        stop_reason="tool_use",
        output_text="Let me check.",
        input_tokens=90,
        output_tokens=30,
        tool_calls=[
            FakeAnthropicToolUseBlock(
                name="get_weather",
                input_payload={"city": "Tel Aviv"},
            )
        ],
    )
    client = FakeWrappedAnthropicClient(response)
    wrapped_client = wrap_anthropic(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeAnthropicResponse:
        return wrapped_client.messages.create(
            model="claude-sonnet-5",
            max_tokens=64,
            messages=[{"role": "user", "content": "hello"}],
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert len(recording_client.tool_calls) == 1
    assert recording_client.tool_calls[0]["trace_id"] == "trace-test"
    assert recording_client.tool_calls[0]["span_id"] == "span-test"
    assert recording_client.tool_calls[0]["tool_name"] == "get_weather"
    assert recording_client.tool_calls[0]["tool_call_source"] == "provider_declared"
    assert recording_client.tool_calls[0]["status"] == "success"
    assert recording_client.tool_calls[0]["input_payload"] == "{'city': 'Tel Aviv'}"


def test_observe_agent_reads_anthropic_telemetry_from_wrapped_response() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeAnthropicResponse(
        stop_reason="end_turn",
        output_text="final answer",
        input_tokens=90,
        output_tokens=30,
    )
    client = FakeWrappedAnthropicClient(response)
    wrapped_client = wrap_anthropic(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeAnthropicResponse:
        return wrapped_client.messages.create(
            model="claude-sonnet-5",
            max_tokens=64,
            messages=[{"role": "user", "content": "hello"}],
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.traces) == 2
    assert recording_client.traces[0]["status"] == "in-progress"
    assert recording_client.traces[1]["status"] == "success"
    assert recording_client.traces[1]["provider"] == "anthropic"
    assert recording_client.traces[1]["raw_status"] == "end_turn"
    assert recording_client.traces[1]["output_text"] == "final answer"
    assert recording_client.traces[1]["total_tokens"] == 120
    assert recording_client.traces[1]["total_cost"] == 0.0005


def test_wrap_gemini_returns_response_without_active_trace() -> None:
    reset_agentops_config()

    response = FakeGeminiResponse(
        finish_reason="STOP",
        output_text="final answer",
        prompt_token_count=40,
        candidates_token_count=20,
    )
    client = FakeWrappedGeminiClient(response)

    wrapped_client = wrap_gemini(client)
    result = wrapped_client.models.generate_content(
        model="gemini-2.5-flash",
        contents="hello",
    )

    assert result is response
    assert client.models.calls == [
        {
            "model": "gemini-2.5-flash",
            "contents": "hello",
        }
    ]


def test_wrap_gemini_creates_span_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeGeminiResponse(
        finish_reason="STOP",
        output_text="final answer",
        prompt_token_count=40,
        candidates_token_count=20,
    )
    client = FakeWrappedGeminiClient(response)
    wrapped_client = wrap_gemini(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeGeminiResponse:
        return wrapped_client.models.generate_content(
            model="gemini-2.5-flash",
            contents="hello",
            agentops_span_name="plan-weather-answer",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert recording_client.spans[0]["name"] == "plan-weather-answer"
    assert recording_client.spans[0]["span_type"] == "llm"
    assert recording_client.spans[0]["provider"] == "gemini"
    assert recording_client.spans[0]["raw_status"] == "stop"
    assert recording_client.spans[0]["output_text"] == "final answer"
    assert recording_client.spans[0]["total_tokens"] == 60
    assert recording_client.spans[0]["total_cost"] == 0.0001
    assert recording_client.spans[0]["status"] == "success"
    assert client.models.calls == [
        {
            "model": "gemini-2.5-flash",
            "contents": "hello",
        }
    ]


def test_wrap_gemini_creates_tool_calls_inside_observed_trace() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeGeminiResponse(
        finish_reason="STOP",
        output_text="Let me check.",
        prompt_token_count=40,
        candidates_token_count=20,
        tool_calls=[
            FakeGeminiFunctionCall(
                name="get_weather",
                args={"city": "Tel Aviv"},
            )
        ],
    )
    client = FakeWrappedGeminiClient(response)
    wrapped_client = wrap_gemini(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeGeminiResponse:
        return wrapped_client.models.generate_content(
            model="gemini-2.5-flash",
            contents="hello",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.spans) == 1
    assert len(recording_client.tool_calls) == 1
    assert recording_client.tool_calls[0]["trace_id"] == "trace-test"
    assert recording_client.tool_calls[0]["span_id"] == "span-test"
    assert recording_client.tool_calls[0]["tool_name"] == "get_weather"
    assert recording_client.tool_calls[0]["tool_call_source"] == "provider_declared"
    assert recording_client.tool_calls[0]["status"] == "success"
    assert recording_client.tool_calls[0]["input_payload"] == "{'city': 'Tel Aviv'}"


def test_observe_agent_reads_gemini_telemetry_from_wrapped_response() -> None:
    reset_agentops_config()
    recording_client = RecordingClient()
    agentops_config._default_client = recording_client

    response = FakeGeminiResponse(
        finish_reason="STOP",
        output_text="final answer",
        prompt_token_count=40,
        candidates_token_count=20,
    )
    client = FakeWrappedGeminiClient(response)
    wrapped_client = wrap_gemini(client)

    @observe_agent(agent_id="agent-test")
    def run_agent() -> FakeGeminiResponse:
        return wrapped_client.models.generate_content(
            model="gemini-2.5-flash",
            contents="hello",
        )

    result = run_agent()

    assert result is response
    assert len(recording_client.traces) == 2
    assert recording_client.traces[0]["status"] == "in-progress"
    assert recording_client.traces[1]["status"] == "success"
    assert recording_client.traces[1]["provider"] == "gemini"
    assert recording_client.traces[1]["raw_status"] == "stop"
    assert recording_client.traces[1]["output_text"] == "final answer"
    assert recording_client.traces[1]["total_tokens"] == 60
    assert recording_client.traces[1]["total_cost"] == 0.0001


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
    assert extract_provider_status(
        "openai",
        FakeOpenAIResponse(
            status="completed",
            output_text="final answer",
            input_tokens=120,
            output_tokens=80,
        ),
    ) == {
        "model": "gpt-4.1-mini",
        "output_text": "final answer",
        "raw_status": "completed",
        "input_tokens": 120,
        "output_tokens": 80,
        "total_tokens": 200,
        "total_cost": 0.0002,
        "tool_calls": [],
    }


def test_extract_provider_status_routes_openai_tool_calls() -> None:
    assert extract_provider_status(
        "openai",
        FakeOpenAIResponse(
            status="completed",
            output_text="final answer",
            input_tokens=120,
            output_tokens=80,
            tool_calls=[
                FakeOpenAIToolCall(
                    name="get_weather",
                    arguments='{"city":"Tel Aviv"}',
                )
            ],
        ),
    ) == {
        "model": "gpt-4.1-mini",
        "output_text": "final answer",
        "raw_status": "completed",
        "input_tokens": 120,
        "output_tokens": 80,
        "total_tokens": 200,
        "total_cost": 0.0002,
        "tool_calls": [
            {
                "tool_name": "get_weather",
                "input_payload": '{"city":"Tel Aviv"}',
            }
        ],
    }


def test_extract_provider_status_routes_anthropic() -> None:
    assert extract_provider_status(
        "anthropic",
        FakeAnthropicResponse(
            stop_reason="end_turn",
            output_text="final answer",
            input_tokens=90,
            output_tokens=30,
        ),
    ) == {
        "model": "claude-sonnet-5",
        "output_text": "final answer",
        "raw_status": "end_turn",
        "input_tokens": 90,
        "output_tokens": 30,
        "total_tokens": 120,
        "total_cost": 0.0005,
        "tool_calls": [],
    }


def test_extract_provider_status_routes_anthropic_tool_calls() -> None:
    assert extract_provider_status(
        "anthropic",
        FakeAnthropicResponse(
            stop_reason="tool_use",
            output_text="Let me check.",
            input_tokens=90,
            output_tokens=30,
            tool_calls=[
                FakeAnthropicToolUseBlock(
                    name="get_weather",
                    input_payload={"city": "Tel Aviv"},
                )
            ],
        ),
    )["tool_calls"] == [
        {
            "tool_name": "get_weather",
            "input_payload": "{'city': 'Tel Aviv'}",
        }
    ]


def test_extract_provider_status_routes_gemini() -> None:
    assert extract_provider_status(
        "gemini",
        FakeGeminiResponse(
            finish_reason="STOP",
            output_text="final answer",
            prompt_token_count=40,
            candidates_token_count=20,
        ),
    ) == {
        "model": "gemini-2.5-flash",
        "output_text": "final answer",
        "raw_status": "stop",
        "input_tokens": 40,
        "output_tokens": 20,
        "total_tokens": 60,
        "total_cost": 0.0001,
        "tool_calls": [],
    }


def test_extract_provider_status_routes_gemini_tool_calls() -> None:
    assert extract_provider_status(
        "gemini",
        FakeGeminiResponse(
            finish_reason="STOP",
            output_text="Let me check.",
            prompt_token_count=40,
            candidates_token_count=20,
            tool_calls=[
                FakeGeminiFunctionCall(
                    name="get_weather",
                    args={"city": "Tel Aviv"},
                )
            ],
        ),
    )["tool_calls"] == [
        {
            "tool_name": "get_weather",
            "input_payload": "{'city': 'Tel Aviv'}",
        }
    ]


def test_extract_provider_status_raises_for_unknown_provider() -> None:
    with pytest.raises(ValueError) as error:
        extract_provider_status(
            "mistral",
            FakeOpenAIResponse(
                status="completed",
                output_text="final answer",
                input_tokens=120,
                output_tokens=80,
            ),
        )

    assert "Unsupported provider" in str(error.value)


def test_extract_provider_status_calculates_cost_for_openai_transcribe() -> None:
    extracted = extract_provider_status(
        "openai",
        FakeOpenAIResponse(
            status="completed",
            output_text="transcript text",
            input_tokens=1000,
            output_tokens=500,
            model="gpt-4o-transcribe",
        ),
    )

    assert extracted["model"] == "gpt-4o-transcribe"
    assert extracted["total_tokens"] == 1500
    assert extracted["total_cost"] == 0.0075
    assert extracted["tool_calls"] == []
