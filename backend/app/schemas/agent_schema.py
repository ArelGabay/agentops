from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

# This file defines the agent data shapes returned by the API.

class AgentSummaryResponse(BaseModel):
    agent_id: str
    name: str
    environment: str
    trace_count: int
    success_rate: float
    average_latency_ms: float | None
    last_trace_started_at: datetime | None
    last_trace_status: str | None
    total_tokens: int
    total_cost: Decimal
