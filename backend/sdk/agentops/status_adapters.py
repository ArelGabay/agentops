from typing import TypedDict

from agentops.errors import AgentOpsStatusAdapterError


AgentOpsStatus = str
ProviderName = str


class AdaptedStatus(TypedDict):
    status: AgentOpsStatus
    raw_status: str


STATUS_MAPPING: dict[str, dict[str, str]] = {
    "openai": {
        "completed": "success",
        "failed": "error",
        "in_progress": "in-progress",
        "queued": "in-progress",
        "cancelled": "canceled",
    },
    "anthropic": {
        "end_turn": "success",
        "max_tokens": "success",
        "stop_sequence": "success",
        "tool_use": "success",
        "error": "error",
        "cancelled": "canceled",
    },
    "gemini": {
        "completed": "success",
        "failed": "error",
        "running": "in-progress",
        "queued": "in-progress",
        "pending": "in-progress",
        "cancelled": "canceled",
    },
}


def adapt_provider_status(provider: ProviderName, status: str) -> AdaptedStatus:
    normalized_provider = provider.strip().lower()
    normalized_status = status.strip().lower()

    provider_mapping = STATUS_MAPPING.get(normalized_provider)
    if provider_mapping is None:
        raise AgentOpsStatusAdapterError(
            f"Unsupported provider '{provider}'. Supported providers: "
            "openai, anthropic, gemini."
        )
    
    adapted_status = provider_mapping.get(normalized_status)
    if adapted_status is None:
        raise AgentOpsStatusAdapterError(
            f"Unsupported status '{status}' for provider '{provider}'."
        )
    
    return {
        "status": adapted_status,
        "raw_status": status,
    }
