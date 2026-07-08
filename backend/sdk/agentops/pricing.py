from decimal import Decimal, ROUND_HALF_UP

# Prices are USD per 1,000,000 tokens.
# The table stores model families instead of every dated/preview suffix so we
# can support more real provider model names with one normalization step.
MODEL_PRICING: dict[str, dict[str, Decimal]] = {
    "openai:gpt-4.1": {
        "input_per_million": Decimal("2.00"),
        "output_per_million": Decimal("8.00"),
    },
    "openai:gpt-4.1-mini": {
        "input_per_million": Decimal("0.40"),
        "output_per_million": Decimal("1.60"),
    },
    "openai:gpt-4.1-nano": {
        "input_per_million": Decimal("0.10"),
        "output_per_million": Decimal("0.40"),
    },
    "openai:gpt-4o-transcribe": {
        "input_per_million": Decimal("2.50"),
        "output_per_million": Decimal("10.00"),
    },
    "anthropic:claude-sonnet-5": {
        "input_per_million": Decimal("2.00"),
        "output_per_million": Decimal("10.00"),
    },
    "gemini:gemini-2.5-flash": {
        "input_per_million": Decimal("0.30"),
        "output_per_million": Decimal("2.50"),
    },
    "gemini:gemini-3.5-flash": {
        "input_per_million": Decimal("1.50"),
        "output_per_million": Decimal("9.00"),
    },
    "gemini:gemini-3.1-flash-lite": {
        "input_per_million": Decimal("0.25"),
        "output_per_million": Decimal("1.50"),
    },
}


def normalize_model_name(provider: str, model: str | None) -> str | None:
    if model is None:
        return None

    normalized_provider = provider.strip().lower()
    normalized_model = model.strip().lower()

    if normalized_provider == "openai":
        if normalized_model.startswith("gpt-4.1-mini"):
            return "gpt-4.1-mini"
        if normalized_model.startswith("gpt-4.1-nano"):
            return "gpt-4.1-nano"
        if normalized_model.startswith("gpt-4.1"):
            return "gpt-4.1"
        if normalized_model.startswith("gpt-4o-transcribe"):
            return "gpt-4o-transcribe"

    if normalized_provider == "anthropic":
        if normalized_model.startswith("claude-sonnet-5"):
            return "claude-sonnet-5"

    if normalized_provider == "gemini":
        if normalized_model.startswith("gemini-3.5-flash"):
            return "gemini-3.5-flash"
        if normalized_model.startswith("gemini-3.1-flash-lite"):
            return "gemini-3.1-flash-lite"
        if normalized_model.startswith("gemini-2.5-flash"):
            return "gemini-2.5-flash"

    return normalized_model


def calculate_total_cost(
    provider: str,
    model: str | None,
    input_tokens: int | None,
    output_tokens: int | None,
) -> float | None:
    normalized_model = normalize_model_name(provider, model)
    if normalized_model is None:
        return None

    pricing_key = f"{provider.strip().lower()}:{normalized_model}"
    pricing = MODEL_PRICING.get(pricing_key)
    if pricing is None:
        return None

    input_count = input_tokens or 0
    output_count = output_tokens or 0

    input_cost = (
        Decimal(input_count) / Decimal("1000000")
    ) * pricing["input_per_million"]
    output_cost = (
        Decimal(output_count) / Decimal("1000000")
    ) * pricing["output_per_million"]

    total_cost = (input_cost + output_cost).quantize(
        Decimal("0.0001"),
        rounding=ROUND_HALF_UP,
    )
    return float(total_cost)
