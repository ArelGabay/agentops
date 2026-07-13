# This package exposes the main SDK entrypoints used by applications:
# the API client, trackers, error types, and provider status adapter.

from agentops.client import AgentOpsClient
from agentops.trackers import SpanTracker, TraceTracker
from agentops.errors import (
    AgentOpsAPIError,
    AgentOpsError,
    AgentOpsRequestError,
    AgentOpsStatusAdapterError,
)
from agentops.status_adapters import adapt_provider_status
from agentops.provider_extractors import extract_provider_status
from agentops.config import (
    configure,
    get_current_span_id,
    get_current_trace_id,
    observe_agent,
    observe_tool,
)
from agentops.integrations.providers import (
    wrap_anthropic,
    wrap_gemini,
    wrap_openai,
)

__all__ = [
    "AgentOpsClient",
    "SpanTracker",
    "TraceTracker",
    "AgentOpsAPIError",
    "AgentOpsError",
    "AgentOpsRequestError",
    "AgentOpsStatusAdapterError",
    "adapt_provider_status",
    "extract_provider_status",
    "configure",
    "get_current_span_id",
    "get_current_trace_id",
    "observe_agent",
    "observe_tool",
    "wrap_openai",
    "wrap_anthropic",
    "wrap_gemini",
]
