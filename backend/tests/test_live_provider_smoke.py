import os
import time

import pytest
import requests

from agentops import (
    AgentOpsClient,
    SpanTracker,
    configure,
    extract_provider_status,
    get_current_trace_id,
    observe_agent,
)

pytestmark = pytest.mark.live_provider


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        pytest.skip(f"Missing required env var: {name}")
    return value


def get_trace_detail(base_url: str, trace_id: str) -> dict:
    response = requests.get(f"{base_url}/traces/{trace_id}", timeout=10)
    response.raise_for_status()
    return response.json()


@observe_agent(
    agent_id="agent-demo-1",
    provider="openai",
    response_arg="response",
)
def run_openai_live_trace(
    prompt: str,
    client: AgentOpsClient,
    provider_client: object,
    model: str,
    trace_state: dict[str, str],
):
    trace_id = get_current_trace_id()
    trace_state["trace_id"] = trace_id

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="prompt-build",
        span_type="workflow",
        input_text="Build the final prompt for the provider call.",
    ) as span:
        time.sleep(0.01)
        provider_prompt = prompt
        span.set_output(provider_prompt)

    response = provider_client.responses.create(
        model=model,
        input=provider_prompt,
    )
    output_text = getattr(response, "output_text", None)

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="openai-response",
        span_type="llm",
        input_text=provider_prompt,
        provider="openai",
        raw_status=response.status,
    ) as span:
        time.sleep(0.03)
        span.set_output(output_text)

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="response-format",
        span_type="workflow",
        input_text=output_text,
    ) as span:
        time.sleep(0.01)
        final_output = output_text.strip()
        span.set_output(final_output)

    return response


@observe_agent(
    agent_id="agent-demo-1",
    provider="anthropic",
    response_arg="response",
)
def run_anthropic_live_trace(
    prompt: str,
    client: AgentOpsClient,
    provider_client: object,
    model: str,
    trace_state: dict[str, str],
):
    trace_id = get_current_trace_id()
    trace_state["trace_id"] = trace_id

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="prompt-build",
        span_type="workflow",
        input_text="Build the final prompt for the provider call.",
    ) as span:
        time.sleep(0.01)
        provider_prompt = prompt
        span.set_output(provider_prompt)

    response = provider_client.messages.create(
        model=model,
        max_tokens=64,
        messages=[{"role": "user", "content": provider_prompt}],
    )
    output_text = ""
    for block in response.content:
        if getattr(block, "type", None) == "text":
            output_text += block.text

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="anthropic-response",
        span_type="llm",
        input_text=provider_prompt,
        provider="anthropic",
        raw_status=response.stop_reason,
    ) as span:
        time.sleep(0.04)
        span.set_output(output_text)

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="response-format",
        span_type="workflow",
        input_text=output_text,
    ) as span:
        time.sleep(0.01)
        final_output = output_text.strip()
        span.set_output(final_output)

    return response


@observe_agent(
    agent_id="agent-demo-1",
    provider="gemini",
    response_arg="response",
)
def run_gemini_live_trace(
    prompt: str,
    client: AgentOpsClient,
    provider_client: object,
    model: str,
    trace_state: dict[str, str],
):
    trace_id = get_current_trace_id()
    trace_state["trace_id"] = trace_id

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="prompt-build",
        span_type="workflow",
        input_text="Build the final prompt for the provider call.",
    ) as span:
        time.sleep(0.01)
        provider_prompt = prompt
        span.set_output(provider_prompt)

    response = provider_client.models.generate_content(
        model=model,
        contents=provider_prompt,
    )
    candidate = response.candidates[0]
    raw_status = str(candidate.finish_reason).split(".")[-1].lower()
    output_text = response.text

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="gemini-response",
        span_type="llm",
        input_text=provider_prompt,
        provider="gemini",
        raw_status=raw_status,
    ) as span:
        time.sleep(0.01)
        span.set_output(output_text)

    with SpanTracker(
        client=client,
        trace_id=trace_id,
        name="response-format",
        span_type="workflow",
        input_text=output_text,
    ) as span:
        time.sleep(0.01)
        final_output = output_text.strip()
        span.set_output(final_output)

    return response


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


def test_openai_live_trace_span_and_evaluation() -> None:
    try:
        from openai import OpenAI
    except ImportError:
        pytest.skip("openai package is not installed")

    base_url = require_env("AGENTOPS_BASE_URL")
    api_key = require_env("OPENAI_API_KEY")
    model = require_env("OPENAI_MODEL")

    provider_client = OpenAI(api_key=api_key)
    agentops_client = AgentOpsClient(base_url=base_url)

    prompt = "Reply with exactly: AgentOps live smoke test"

    configure(base_url=agentops_client.base_url)
    trace_state: dict[str, str] = {}
    response = run_openai_live_trace(
        prompt,
        agentops_client,
        provider_client,
        model,
        trace_state,
    )
    extracted = extract_provider_status("openai", response)
    output_text = response.output_text
    final_output = output_text.strip()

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

    trace_detail = get_trace_detail(base_url, trace_id)

    assert trace_detail["status"] == "success"
    assert trace_detail["provider"] == "openai"
    assert trace_detail["raw_status"] == extracted["raw_status"]
    assert trace_detail["output_text"] == final_output
    assert len(trace_detail["spans"]) == 3

    assert trace_detail["spans"][0]["name"] == "prompt-build"
    assert trace_detail["spans"][0]["status"] == "success"
    assert (trace_detail["spans"][0]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][0]["output_text"] == prompt

    assert trace_detail["spans"][1]["name"] == "openai-response"
    assert trace_detail["spans"][1]["provider"] == "openai"
    assert trace_detail["spans"][1]["status"] == "success"
    assert trace_detail["spans"][1]["raw_status"] == extracted["raw_status"]
    assert (trace_detail["spans"][1]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][1]["output_text"] == output_text

    assert trace_detail["spans"][2]["name"] == "response-format"
    assert trace_detail["spans"][2]["status"] == "success"
    assert (trace_detail["spans"][2]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][2]["output_text"] == final_output
    assert len(trace_detail["evaluations"]) >= 1


def test_anthropic_live_trace_span_and_evaluation() -> None:
    try:
        from anthropic import Anthropic
    except ImportError:
        pytest.skip("anthropic package is not installed")

    base_url = require_env("AGENTOPS_BASE_URL")
    api_key = require_env("ANTHROPIC_API_KEY")
    model = require_env("ANTHROPIC_MODEL")

    provider_client = Anthropic(api_key=api_key)
    agentops_client = AgentOpsClient(base_url=base_url)

    prompt = "Reply with exactly: AgentOps live smoke test"

    configure(base_url=agentops_client.base_url)
    trace_state: dict[str, str] = {}
    response = run_anthropic_live_trace(
        prompt,
        agentops_client,
        provider_client,
        model,
        trace_state,
    )
    extracted = extract_provider_status("anthropic", response)
    output_text = extracted["output_text"] or ""
    final_output = output_text.strip()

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

    trace_detail = get_trace_detail(base_url, trace_id)

    assert trace_detail["status"] == "success"
    assert trace_detail["provider"] == "anthropic"
    assert trace_detail["raw_status"] == extracted["raw_status"]
    assert trace_detail["output_text"] == final_output
    assert len(trace_detail["spans"]) == 3

    assert trace_detail["spans"][0]["name"] == "prompt-build"
    assert trace_detail["spans"][0]["status"] == "success"
    assert (trace_detail["spans"][0]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][0]["output_text"] == prompt

    assert trace_detail["spans"][1]["name"] == "anthropic-response"
    assert trace_detail["spans"][1]["provider"] == "anthropic"
    assert trace_detail["spans"][1]["status"] == "success"
    assert trace_detail["spans"][1]["raw_status"] == extracted["raw_status"]
    assert (trace_detail["spans"][1]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][1]["output_text"] == output_text

    assert trace_detail["spans"][2]["name"] == "response-format"
    assert trace_detail["spans"][2]["status"] == "success"
    assert (trace_detail["spans"][2]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][2]["output_text"] == final_output

    assert len(trace_detail["evaluations"]) >= 1


def test_gemini_live_trace_span_and_evaluation() -> None:
    try:
        from google import genai
    except ImportError:
        pytest.skip("google-genai package is not installed")

    base_url = require_env("AGENTOPS_BASE_URL")
    api_key = require_env("GEMINI_API_KEY")
    model = require_env("GEMINI_MODEL")

    provider_client = genai.Client(api_key=api_key)
    agentops_client = AgentOpsClient(base_url=base_url)

    prompt = "Reply with exactly: AgentOps live smoke test"

    configure(base_url=agentops_client.base_url)
    trace_state: dict[str, str] = {}
    response = run_gemini_live_trace(
        prompt,
        agentops_client,
        provider_client,
        model,
        trace_state,
    )
    extracted = extract_provider_status("gemini", response)
    output_text = response.text
    final_output = output_text.strip()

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

    trace_detail = get_trace_detail(base_url, trace_id)

    assert trace_detail["status"] == "success"
    assert trace_detail["provider"] == "gemini"
    assert trace_detail["raw_status"] == extracted["raw_status"]
    assert trace_detail["output_text"] == final_output
    assert len(trace_detail["spans"]) == 3

    assert trace_detail["spans"][0]["name"] == "prompt-build"
    assert trace_detail["spans"][0]["status"] == "success"
    assert (trace_detail["spans"][0]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][0]["output_text"] == prompt

    assert trace_detail["spans"][1]["name"] == "gemini-response"
    assert trace_detail["spans"][1]["provider"] == "gemini"
    assert trace_detail["spans"][1]["status"] == "success"
    assert trace_detail["spans"][1]["raw_status"] == extracted["raw_status"]
    assert (trace_detail["spans"][1]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][1]["output_text"] == output_text

    assert trace_detail["spans"][2]["name"] == "response-format"
    assert trace_detail["spans"][2]["status"] == "success"
    assert (trace_detail["spans"][2]["latency_ms"] or 0) >= 10
    assert trace_detail["spans"][2]["output_text"] == final_output

    assert len(trace_detail["evaluations"]) >= 1
