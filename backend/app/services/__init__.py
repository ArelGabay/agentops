# This package re-exports the service-layer functions used by controllers.

from app.services.health_service import get_health_status
from app.services.errors import ResourceNotFoundError, DemoSeedResetRequiredError
from app.services.evaluation_service import get_recent_evaluations, ingest_evaluation
from app.services.span_service import ingest_span, finalize_span
from app.services.trace_service import get_recent_traces, get_trace_detail, ingest_trace, finalize_trace
from app.services.dashboard_service import get_dashboard_summary
from app.services.settings_service import get_settings_summary, save_settings_preferences
from app.services.demo_seed_service import DemoSeedSummary, seed_demo_data
from app.services.agent_service import get_agents_summary
from app.services.tool_call_service import ingest_tool_call, get_tool_calls_for_trace

__all__ = [
    "get_health_status",
    "ResourceNotFoundError",
    "get_recent_evaluations",
    "get_recent_traces",
    "get_trace_detail",
    "ingest_evaluation",
    "ingest_span",
    "finalize_span",
    "ingest_trace",
    "finalize_trace",
    "get_dashboard_summary",
    "get_agents_summary",
    "get_settings_summary",
    "save_settings_preferences",
    "DemoSeedSummary",
    "seed_demo_data",
    "DemoSeedResetRequiredError",
    "ingest_tool_call",
    "get_tool_calls_for_trace",
]
