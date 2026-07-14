import os
import time

import pytest
import requests

from agentops import (
    AgentOpsClient,
    configure,
    extract_provider_status,
    get_current_trace_id,
    observe_agent,
    wrap_anthropic,
    wrap_gemini,
    wrap_openai,
)

pytestmark = pytest.mark.live_provider


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        pytest.skip(f"Missing required env var: {name}")
    return value


def skip_if_live_provider_quota_error(error: Exception, provider: str) -> None:
    message = str(error)
    quota_markers = [
        "429",
        "RESOURCE_EXHAUSTED",
        "rate limit",
        "quota",
        "Too Many Requests",
    ]

    if any(marker in message for marker in quota_markers):
        pytest.skip(f"{provider} live test skipped because provider quota was exceeded.")


def get_trace_detail(base_url: str, trace_id: str) -> dict:
    response = requests.get(f"{base_url}/traces/{trace_id}", timeout=10)
    response.raise_for_status()
    return response.json()


def get_anthropic_output_text(response: object) -> str:
    output_text = ""
    for block in getattr(response, "content", []):
        if getattr(block, "type", None) == "text":
            output_text += getattr(block, "text", "")
    return output_text


def assert_trace_has_provider_spans_and_tool_calls(
    trace_detail: dict,
    provider: str,
    span_names: list[str],
) -> None:
    assert trace_detail["status"] == "success"
    assert trace_detail["provider"] == provider
    assert len(trace_detail["spans"]) == 3
    assert len(trace_detail["tool_calls"]) >= 2

    actual_span_names = [span["name"] for span in trace_detail["spans"]]
    assert actual_span_names == span_names

    for span in trace_detail["spans"]:
        assert span["provider"] == provider
        assert span["status"] == "success"
        assert (span["latency_ms"] or 0) >= 0

    observed_tool_call = next(
        tool_call
        for tool_call in trace_detail["tool_calls"]
        if tool_call["tool_name"] == "get_weather"
        and tool_call["tool_call_source"] == "observed"
        and tool_call["input_payload"] == "kwargs={'city': 'Tel Aviv'}"
    )
    assert observed_tool_call["status"] == "success"
    assert observed_tool_call["output_payload"] == '{"temperature":"31C","condition":"sunny"}'
    assert (observed_tool_call["latency_ms"] or 0) >= 0

    provider_tool_call = next(
        tool_call
        for tool_call in trace_detail["tool_calls"]
        if tool_call["tool_name"] == "get_weather"
        and tool_call["tool_call_source"] == "provider_declared"
        and tool_call["input_payload"] != "kwargs={'city': 'Tel Aviv'}"
    )
    assert provider_tool_call["status"] == "success"
    assert provider_tool_call["input_payload"] is not None
    assert provider_tool_call["output_payload"] == '{"temperature":"31C","condition":"sunny"}'

    provider_span = next(
        span for span in trace_detail["spans"] if span["name"] == "call-weather-tool"
    )
    assert observed_tool_call["span_id"] == provider_span["id"]
    assert provider_tool_call["span_id"] == provider_span["id"]


def get_weather(city: str) -> str:
    _ = city
    time.sleep(0.1)
    return '{"temperature":"31C","condition":"sunny"}'


def attach_observed_tool_call_to_provider_span(
    agentops_client: AgentOpsClient,
    base_url: str,
    trace_id: str,
) -> dict:
    trace_detail = get_trace_detail(base_url, trace_id)
    provider_span = next(
        span for span in trace_detail["spans"] if span["name"] == "call-weather-tool"
    )

    agentops_client.create_tool_call(
        trace_id=trace_id,
        span_id=provider_span["id"],
        tool_name="get_weather",
        tool_call_source="observed",
        status="success",
        input_payload="kwargs={'city': 'Tel Aviv'}",
        output_payload='{"temperature":"31C","condition":"sunny"}',
        latency_ms=105,
    )

    return get_trace_detail(base_url, trace_id)


@observe_agent(agent_id="agent-demo-1")
def run_openai_live_trace(
    provider_client: object,
    model: str,
    trace_state: dict[str, str],
):
    trace_id = get_current_trace_id()
    trace_state["trace_id"] = trace_id
    weather_payload = get_weather(city="Tel Aviv")

    provider_client.responses.create(
        model=model,
        input=(
            "A user wants today's weather in Tel Aviv. "
            "In one short sentence, explain what information you need "
            "before you can answer well."
        ),
        agentops_span_name="plan-weather-answer",
    )

    provider_client.responses.create(
        model=model,
        input=(
            "Get today's weather in Tel Aviv. "
            "Use the weather tool to fetch the data."
        ),
        agentops_span_name="call-weather-tool",
        agentops_tool_output='{"temperature":"31C","condition":"sunny"}',
        tools=[
            {
                "type": "function",
                "name": "get_weather",
                "description": "Get the weather for a city.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "The city name.",
                        }
                    },
                    "required": ["city"],
                    "additionalProperties": False,
                },
            }
        ],
    )

    return provider_client.responses.create(
        model=model,
        input=(
            "The weather tool already returned this result:\n"
            f"{weather_payload}\n\n"
            "Write a short final answer for the user."
        ),
        agentops_span_name="write-weather-summary",
    )


@observe_agent(agent_id="agent-demo-1")
def run_anthropic_live_trace(
    provider_client: object,
    model: str,
    trace_state: dict[str, str],
):
    trace_id = get_current_trace_id()
    trace_state["trace_id"] = trace_id
    weather_payload = get_weather(city="Tel Aviv")

    provider_client.messages.create(
        model=model,
        max_tokens=64,
        messages=[
            {
                "role": "user",
                "content": (
                    "A user wants today's weather in Tel Aviv. "
                    "In one short sentence, explain what information you need "
                    "before you can answer well."
                ),
            }
        ],
        agentops_span_name="plan-weather-answer",
    )

    provider_client.messages.create(
        model=model,
        max_tokens=128,
        messages=[
            {
                "role": "user",
                "content": (
                    "Get today's weather in Tel Aviv. "
                    "Use the weather tool to fetch the data."
                ),
            }
        ],
        agentops_span_name="call-weather-tool",
        agentops_tool_output='{"temperature":"31C","condition":"sunny"}',
        tools=[
            {
                "name": "get_weather",
                "description": "Get the weather for a city.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string"},
                    },
                    "required": ["city"],
                },
            }
        ],
    )

    return provider_client.messages.create(
        model=model,
        max_tokens=64,
        messages=[
            {
                "role": "user",
                "content": (
                    "The weather tool already returned this result:\n"
                    f"{weather_payload}\n\n"
                    "Write a short final answer for the user."
                ),
            }
        ],
        agentops_span_name="write-weather-summary",
    )


@observe_agent(agent_id="agent-demo-1")
def run_gemini_live_trace(
    provider_client: object,
    model: str,
    trace_state: dict[str, str],
):
    trace_id = get_current_trace_id()
    trace_state["trace_id"] = trace_id
    weather_payload = get_weather(city="Tel Aviv")

    provider_client.models.generate_content(
        model=model,
        contents=(
            "A user wants today's weather in Tel Aviv. "
            "In one short sentence, explain what information you need "
            "before you can answer well."
        ),
        agentops_span_name="plan-weather-answer",
    )

    provider_client.models.generate_content(
        model=model,
        contents=(
            "Get today's weather in Tel Aviv. "
            "Use the weather tool to fetch the data."
        ),
        agentops_span_name="call-weather-tool",
        agentops_tool_output='{"temperature":"31C","condition":"sunny"}',
        config={
            "tools": [
                {
                    "function_declarations": [
                        {
                            "name": "get_weather",
                            "description": "Get the weather for a city.",
                            "parameters": {
                                "type": "OBJECT",
                                "properties": {
                                    "city": {"type": "STRING"},
                                },
                                "required": ["city"],
                            },
                        }
                    ]
                }
            ]
        },
    )

    return provider_client.models.generate_content(
        model=model,
        contents=(
            "The weather tool already returned this result:\n"
            f"{weather_payload}\n\n"
            "Write a short final answer for the user."
        ),
        agentops_span_name="write-weather-summary",
    )


def test_openai_live_env_is_configured() -> None:
    require_env("AGENTOPS_BASE_URL")
    require_env("OPENAI_API_KEY")
    require_env("OPENAI_MODEL")


def test_anthropic_live_env_is_configured() -> None:
    require_env("AGENTOPS_BASE_URL")
    require_env("ANTHROPIC_API_KEY")
    require_env("ANTHROPIC_MODEL")


def test_gemini_live_env_is_configured() -> None:
    require_env("AGENTOPS_BASE_URL")
    require_env("GEMINI_API_KEY")
    require_env("GEMINI_MODEL")


def test_openai_live_trace_spans_tool_calls_and_evaluation() -> None:
    try:
        from openai import OpenAI
    except ImportError:
        pytest.skip("openai package is not installed")

    base_url = require_env("AGENTOPS_BASE_URL")
    api_key = require_env("OPENAI_API_KEY")
    model = require_env("OPENAI_MODEL")

    provider_client = OpenAI(api_key=api_key)
    wrapped_provider_client = wrap_openai(provider_client)
    agentops_client = AgentOpsClient(base_url=base_url)

    configure(base_url=agentops_client.base_url)
    trace_state: dict[str, str] = {}
    try:
        response = run_openai_live_trace(
            wrapped_provider_client,
            model,
            trace_state,
        )
    except Exception as error:
        skip_if_live_provider_quota_error(error, "OpenAI")
        raise
    extracted = extract_provider_status("openai", response)
    final_output = (response.output_text or "").strip()

    trace_id = trace_state.get("trace_id")
    assert trace_id is not None

    evaluation_response = requests.post(
        f"{base_url}/evaluations",
        json={
            "trace_id": trace_id,
            "evaluator_name": "live-provider-smoke",
            "score": "1.0",
            "result": "pass",
            "feedback": "OpenAI live smoke test completed.",
        },
        timeout=10,
    )
    evaluation_response.raise_for_status()

    trace_detail = attach_observed_tool_call_to_provider_span(
        agentops_client,
        base_url,
        trace_id,
    )

    assert trace_detail["raw_status"] == extracted["raw_status"]
    assert trace_detail["output_text"] == final_output
    assert len(trace_detail["evaluations"]) >= 1
    assert_trace_has_provider_spans_and_tool_calls(
        trace_detail,
        "openai",
        [
            "plan-weather-answer",
            "call-weather-tool",
            "write-weather-summary",
        ],
    )


def test_anthropic_live_trace_spans_tool_calls_and_evaluation() -> None:
    try:
        from anthropic import Anthropic
    except ImportError:
        pytest.skip("anthropic package is not installed")

    base_url = require_env("AGENTOPS_BASE_URL")
    api_key = require_env("ANTHROPIC_API_KEY")
    model = require_env("ANTHROPIC_MODEL")

    provider_client = Anthropic(api_key=api_key)
    wrapped_provider_client = wrap_anthropic(provider_client)
    agentops_client = AgentOpsClient(base_url=base_url)

    configure(base_url=agentops_client.base_url)
    trace_state: dict[str, str] = {}
    try:
        response = run_anthropic_live_trace(
            wrapped_provider_client,
            model,
            trace_state,
        )
    except Exception as error:
        skip_if_live_provider_quota_error(error, "Anthropic")
        raise
    extracted = extract_provider_status("anthropic", response)
    final_output = get_anthropic_output_text(response).strip()

    trace_id = trace_state.get("trace_id")
    assert trace_id is not None

    evaluation_response = requests.post(
        f"{base_url}/evaluations",
        json={
            "trace_id": trace_id,
            "evaluator_name": "live-provider-smoke",
            "score": "1.0",
            "result": "pass",
            "feedback": "Anthropic live smoke test completed.",
        },
        timeout=10,
    )
    evaluation_response.raise_for_status()

    trace_detail = attach_observed_tool_call_to_provider_span(
        agentops_client,
        base_url,
        trace_id,
    )

    assert trace_detail["raw_status"] == extracted["raw_status"]
    assert trace_detail["output_text"] == final_output
    assert len(trace_detail["evaluations"]) >= 1
    assert_trace_has_provider_spans_and_tool_calls(
        trace_detail,
        "anthropic",
        [
            "plan-weather-answer",
            "call-weather-tool",
            "write-weather-summary",
        ],
    )


def test_gemini_live_trace_spans_tool_calls_and_evaluation() -> None:
    try:
        from google import genai
    except ImportError:
        pytest.skip("google-genai package is not installed")

    base_url = require_env("AGENTOPS_BASE_URL")
    api_key = require_env("GEMINI_API_KEY")
    model = require_env("GEMINI_MODEL")

    provider_client = genai.Client(api_key=api_key)
    wrapped_provider_client = wrap_gemini(provider_client)
    agentops_client = AgentOpsClient(base_url=base_url)

    configure(base_url=agentops_client.base_url)
    trace_state: dict[str, str] = {}
    try:
        response = run_gemini_live_trace(
            wrapped_provider_client,
            model,
            trace_state,
        )
    except Exception as error:
        skip_if_live_provider_quota_error(error, "Gemini")
        raise
    extracted = extract_provider_status("gemini", response)
    final_output = (response.text or "").strip()

    trace_id = trace_state.get("trace_id")
    assert trace_id is not None

    evaluation_response = requests.post(
        f"{base_url}/evaluations",
        json={
            "trace_id": trace_id,
            "evaluator_name": "live-provider-smoke",
            "score": "1.0",
            "result": "pass",
            "feedback": "Gemini live smoke test completed.",
        },
        timeout=10,
    )
    evaluation_response.raise_for_status()

    trace_detail = attach_observed_tool_call_to_provider_span(
        agentops_client,
        base_url,
        trace_id,
    )

    assert trace_detail["raw_status"] == extracted["raw_status"]
    assert trace_detail["output_text"] == final_output
    assert len(trace_detail["evaluations"]) >= 1
    assert_trace_has_provider_spans_and_tool_calls(
        trace_detail,
        "gemini",
        [
            "plan-weather-answer",
            "call-weather-tool",
            "write-weather-summary",
        ],
    )
