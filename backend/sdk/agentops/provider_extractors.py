from typing import Any, TypedDict

from agentops.pricing import calculate_total_cost


class ExtractedToolCall(TypedDict):
    tool_name: str
    input_payload: str | None


class ExtractedProviderTelemetry(TypedDict):
    model: str | None
    output_text: str | None
    raw_status: str
    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    total_cost: float | None
    tool_calls: list[ExtractedToolCall]


def extract_openai_tool_calls(response: Any) -> list[ExtractedToolCall]:
    extracted_tool_calls: list[ExtractedToolCall] = []

    # Unit tests use a lightweight fake `tool_calls` field, while the real
    # OpenAI Responses API returns function calls inside `response.output`.
    for tool_call in getattr(response, "tool_calls", []):
        extracted_tool_calls.append(
            {
                "tool_name": getattr(tool_call, "name", "unknown-tool"),
                "input_payload": getattr(tool_call, "arguments", None),
            }
        )

    if extracted_tool_calls:
        return extracted_tool_calls

    for output_item in getattr(response, "output", []):
        if getattr(output_item, "type", None) != "function_call":
            continue

        extracted_tool_calls.append(
            {
                "tool_name": getattr(output_item, "name", "unknown-tool"),
                "input_payload": getattr(output_item, "arguments", None),
            }
        )

    return extracted_tool_calls


def extract_openai_status(response: Any) -> ExtractedProviderTelemetry:
    raw_status = response.status
    usage = getattr(response, "usage", None)

    input_tokens = getattr(usage, "input_tokens", None)
    output_tokens = getattr(usage, "output_tokens", None)

    total_tokens = None
    if input_tokens is not None or output_tokens is not None:
        total_tokens = (input_tokens or 0) + (output_tokens or 0)

    model = getattr(response, "model", None)
    total_cost = calculate_total_cost(
        "openai",
        model,
        input_tokens,
        output_tokens,
    )
    tool_calls = extract_openai_tool_calls(response)

    return {
        "model": model,
        "output_text": getattr(response, "output_text", None),
        "raw_status": raw_status,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "tool_calls": tool_calls,
    }


def extract_anthropic_status(response: Any) -> ExtractedProviderTelemetry:
    raw_status = response.stop_reason
    usage = getattr(response, "usage", None)

    input_tokens = getattr(usage, "input_tokens", None)
    output_tokens = getattr(usage, "output_tokens", None)

    total_tokens = None
    if input_tokens is not None or output_tokens is not None:
        total_tokens = (input_tokens or 0) + (output_tokens or 0)

    model = getattr(response, "model", None)
    total_cost = calculate_total_cost(
        "anthropic",
        model,
        input_tokens,
        output_tokens,
    )

    output_text = None
    content = getattr(response, "content", None)
    if content:
        first_block = content[0]
        output_text = getattr(first_block, "text", None)
    tool_calls = extract_anthropic_tool_calls(response)

    return {
        "model": model,
        "output_text": output_text,
        "raw_status": raw_status,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "tool_calls": tool_calls,
    }


def extract_gemini_status(response: Any) -> ExtractedProviderTelemetry:
    candidate = response.candidates[0]
    raw_status = str(candidate.finish_reason).split(".")[-1].lower()

    usage = getattr(response, "usage_metadata", None)

    prompt_tokens = getattr(usage, "prompt_token_count", None)
    output_tokens = getattr(usage, "candidates_token_count", None)

    total_tokens = None
    if prompt_tokens is not None or output_tokens is not None:
        total_tokens = (prompt_tokens or 0) + (output_tokens or 0)

    model = getattr(response, "model_version", None) or getattr(response, "model", None)
    total_cost = calculate_total_cost(
        "gemini",
        model,
        prompt_tokens,
        output_tokens,
    )
    tool_calls = extract_gemini_tool_calls(response)

    return {
        "model": model,
        "output_text": getattr(response, "text", None),
        "raw_status": raw_status,
        "input_tokens": prompt_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "tool_calls": tool_calls,
    }


def extract_anthropic_tool_calls(response: Any) -> list[ExtractedToolCall]:
    extracted_tool_calls: list[ExtractedToolCall] = []

    for block in getattr(response, "content", []):
        if getattr(block, "type", None) != "tool_use":
            continue

        input_payload = getattr(block, "input", None)
        if input_payload is not None and not isinstance(input_payload, str):
            input_payload = repr(input_payload)

        extracted_tool_calls.append(
            {
                "tool_name": getattr(block, "name", "unknown-tool"),
                "input_payload": input_payload,
            }
        )

    return extracted_tool_calls


def extract_gemini_tool_calls(response: Any) -> list[ExtractedToolCall]:
    extracted_tool_calls: list[ExtractedToolCall] = []

    for candidate in getattr(response, "candidates", []):
        content = getattr(candidate, "content", None)
        if content is None:
            continue

        for part in getattr(content, "parts", []):
            function_call = getattr(part, "function_call", None)
            if function_call is None:
                continue

            input_payload = getattr(function_call, "args", None)
            if input_payload is not None and not isinstance(input_payload, str):
                input_payload = repr(input_payload)

            extracted_tool_calls.append(
                {
                    "tool_name": getattr(function_call, "name", "unknown-tool"),
                    "input_payload": input_payload,
                }
            )

    return extracted_tool_calls


def extract_provider_status(
    provider: str,
    response: Any,
) -> ExtractedProviderTelemetry:
    normalized_provider = provider.strip().lower()

    if normalized_provider == "openai":
        return extract_openai_status(response)
    
    if normalized_provider == "anthropic":
        return extract_anthropic_status(response)
    
    if normalized_provider == "gemini":
        return extract_gemini_status(response)
    
    raise ValueError(f"Unsupported provider '{provider}'.")
