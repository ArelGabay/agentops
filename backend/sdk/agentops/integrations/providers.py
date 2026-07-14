from typing import Any

from agentops.config import (
    _consume_observed_tool_result,
    _current_span_id,
    get_configured_client,
    peek_current_trace_id,
)
from agentops.provider_extractors import extract_provider_status
from agentops.trackers import SpanTracker


def wrap_openai(client: Any) -> Any:
    original_create = client.responses.create

    def wrapped_create(*args: Any, **kwargs: Any) -> Any:
        trace_id = peek_current_trace_id()
        if trace_id is None:
            return original_create(*args, **kwargs)
        
        agentops_client = get_configured_client()
        span_name = kwargs.pop("agentops_span_name", "openai-response")
        tool_output = kwargs.pop("agentops_tool_output", None)
        tool_latency_ms = kwargs.pop("agentops_tool_latency_ms", None)
        input_text = kwargs.get("input")
        if input_text is not None and not isinstance(input_text, str):
            input_text = repr(input_text)
        response = None
        extracted = None
        
        with SpanTracker(
            client=agentops_client,
            trace_id=trace_id,
            name=span_name,
            span_type="llm",
            input_text=input_text,
        ) as span:
            span_id = span.id
            if span_id is None:
                raise RuntimeError("OpenAI span id is missing after span creation.")

            span_token = _current_span_id.set(span_id)

            try:
                response = original_create(*args, **kwargs)
                extracted = extract_provider_status("openai", response)

                span.provider = "openai"
                span.raw_status = extracted["raw_status"]
                span.total_tokens = extracted["total_tokens"]
                span.total_cost = extracted["total_cost"]

                if extracted["output_text"] is not None:
                    span.set_output(extracted["output_text"])
            finally:
                _current_span_id.reset(span_token)

        if response is None or extracted is None:
            raise RuntimeError("OpenAI wrapper finished without a response.")

        for tool_call in extracted["tool_calls"]:
            observed_tool_result = _consume_observed_tool_result(tool_call["tool_name"])
            agentops_client.create_tool_call(
                trace_id=trace_id,
                span_id=span.id,
                tool_name=tool_call["tool_name"],
                tool_call_source="provider_declared",
                status=(
                    observed_tool_result["status"]
                    if observed_tool_result is not None
                    else "success"
                ),
                input_payload=tool_call["input_payload"],
                output_payload=(
                    observed_tool_result["output_payload"]
                    if observed_tool_result is not None
                    else tool_output
                ),
                latency_ms=(
                    observed_tool_result["latency_ms"]
                    if observed_tool_result is not None
                    else tool_latency_ms
                ),
            )

        setattr(
            response,
            "_agentops_telemetry",
            {
                "provider": "openai",
                "raw_status": extracted["raw_status"],
                "output_text": extracted["output_text"],
                "total_tokens": extracted["total_tokens"],
                "total_cost": extracted["total_cost"],
            },
        )

        return response

    client.responses.create = wrapped_create
    return client


def wrap_anthropic(client: Any) -> Any:
    original_create = client.messages.create

    def wrapped_create(*args: Any, **kwargs: Any) -> Any:
        trace_id = peek_current_trace_id()
        if trace_id is None:
            return original_create(*args, **kwargs)

        agentops_client = get_configured_client()
        span_name = kwargs.pop("agentops_span_name", "anthropic-response")
        tool_output = kwargs.pop("agentops_tool_output", None)
        tool_latency_ms = kwargs.pop("agentops_tool_latency_ms", None)
        input_text = kwargs.get("messages")
        if input_text is not None and not isinstance(input_text, str):
            input_text = repr(input_text)
        response = None
        extracted = None

        with SpanTracker(
            client=agentops_client,
            trace_id=trace_id,
            name=span_name,
            span_type="llm",
            input_text=input_text,
        ) as span:
            span_id = span.id
            if span_id is None:
                raise RuntimeError("Anthropic span id is missing after span creation.")

            span_token = _current_span_id.set(span_id)

            try:
                response = original_create(*args, **kwargs)
                extracted = extract_provider_status("anthropic", response)

                span.provider = "anthropic"
                span.raw_status = extracted["raw_status"]
                span.total_tokens = extracted["total_tokens"]
                span.total_cost = extracted["total_cost"]

                if extracted["output_text"] is not None:
                    span.set_output(extracted["output_text"])
            finally:
                _current_span_id.reset(span_token)

        if response is None or extracted is None:
            raise RuntimeError("Anthropic wrapper finished without a response.")

        for tool_call in extracted["tool_calls"]:
            observed_tool_result = _consume_observed_tool_result(tool_call["tool_name"])
            agentops_client.create_tool_call(
                trace_id=trace_id,
                span_id=span.id,
                tool_name=tool_call["tool_name"],
                tool_call_source="provider_declared",
                status=(
                    observed_tool_result["status"]
                    if observed_tool_result is not None
                    else "success"
                ),
                input_payload=tool_call["input_payload"],
                output_payload=(
                    observed_tool_result["output_payload"]
                    if observed_tool_result is not None
                    else tool_output
                ),
                latency_ms=(
                    observed_tool_result["latency_ms"]
                    if observed_tool_result is not None
                    else tool_latency_ms
                ),
            )

        setattr(
            response,
            "_agentops_telemetry",
            {
                "provider": "anthropic",
                "raw_status": extracted["raw_status"],
                "output_text": extracted["output_text"],
                "total_tokens": extracted["total_tokens"],
                "total_cost": extracted["total_cost"],
            },
        )

        return response

    client.messages.create = wrapped_create
    return client


def wrap_gemini(client: Any) -> Any:
    original_generate_content = client.models.generate_content

    def wrapped_generate_content(*args: Any, **kwargs: Any) -> Any:
        trace_id = peek_current_trace_id()
        if trace_id is None:
            return original_generate_content(*args, **kwargs)

        agentops_client = get_configured_client()
        span_name = kwargs.pop("agentops_span_name", "gemini-response")
        tool_output = kwargs.pop("agentops_tool_output", None)
        tool_latency_ms = kwargs.pop("agentops_tool_latency_ms", None)
        input_text = kwargs.get("contents")
        if input_text is not None and not isinstance(input_text, str):
            input_text = repr(input_text)
        response = None
        extracted = None

        with SpanTracker(
            client=agentops_client,
            trace_id=trace_id,
            name=span_name,
            span_type="llm",
            input_text=input_text,
        ) as span:
            span_id = span.id
            if span_id is None:
                raise RuntimeError("Gemini span id is missing after span creation.")

            span_token = _current_span_id.set(span_id)

            try:
                response = original_generate_content(*args, **kwargs)
                extracted = extract_provider_status("gemini", response)

                span.provider = "gemini"
                span.raw_status = extracted["raw_status"]
                span.total_tokens = extracted["total_tokens"]
                span.total_cost = extracted["total_cost"]

                if extracted["output_text"] is not None:
                    span.set_output(extracted["output_text"])
            finally:
                _current_span_id.reset(span_token)

        if response is None or extracted is None:
            raise RuntimeError("Gemini wrapper finished without a response.")

        for tool_call in extracted["tool_calls"]:
            observed_tool_result = _consume_observed_tool_result(tool_call["tool_name"])
            agentops_client.create_tool_call(
                trace_id=trace_id,
                span_id=span.id,
                tool_name=tool_call["tool_name"],
                tool_call_source="provider_declared",
                status=(
                    observed_tool_result["status"]
                    if observed_tool_result is not None
                    else "success"
                ),
                input_payload=tool_call["input_payload"],
                output_payload=(
                    observed_tool_result["output_payload"]
                    if observed_tool_result is not None
                    else tool_output
                ),
                latency_ms=(
                    observed_tool_result["latency_ms"]
                    if observed_tool_result is not None
                    else tool_latency_ms
                ),
            )

        setattr(
            response,
            "_agentops_telemetry",
            {
                "provider": "gemini",
                "raw_status": extracted["raw_status"],
                "output_text": extracted["output_text"],
                "total_tokens": extracted["total_tokens"],
                "total_cost": extracted["total_cost"],
            },
        )

        return response

    client.models.generate_content = wrapped_generate_content
    return client
