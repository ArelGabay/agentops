from types import TracebackType
from typing import Any, Self

from agentops.client import AgentOpsClient
from agentops.utils import latency_ms, to_iso, utc_now
from agentops.status_adapters import adapt_provider_status

# TraceTracker is the main SDK context manager for one observed agent run.
# It measures timing locally and reports the final trace when the block exits.


class TraceTracker:
    def __init__(
        self,
        client: AgentOpsClient,
        agent_id: str,
        input_text: str | None = None,
        provider: str | None = None,
        raw_status: str | None = None,
    ) -> None:
        self.client = client
        self.agent_id = agent_id
        self.input_text = input_text
        self.provider = provider
        self.raw_status = raw_status
        self.output_text: str | None = None
        self.total_tokens: int | None = None
        self.total_cost: float | None = None
        self.started_at = utc_now()
        self.ended_at = self.started_at
        self.response: dict[str, Any] | None = None

    def __enter__(self) -> Self:
        # The trace is created as soon as the block starts so nested spans
        # can attach to a real trace id while work is still running.
        self.started_at = utc_now()

        initial_status = "in-progress"
        initial_raw_status = self.raw_status if self.provider and self.raw_status else None

        self.response = self.client.create_trace(
            agent_id=self.agent_id,
            provider=self.provider,
            status=initial_status,
            raw_status=initial_raw_status,
            input_text=self.input_text,
            started_at=to_iso(self.started_at),
        )
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.ended_at = utc_now()

        # Error exits always report "error". Otherwise, provider-aware tracking
        # can translate a provider-native raw status before we fall back to the
        # default success path.
        if exc_type:
            status = "error"
            raw_status = self.raw_status
        elif self.provider and self.raw_status:
            adapted = adapt_provider_status(self.provider, self.raw_status)
            status = adapted["status"]
            raw_status = adapted["raw_status"]
        else:
            status = "success"
            raw_status = None

        trace_id = self.id
        if trace_id is None:
            raise RuntimeError("Trace id is missing before trace finalization.")

        # The tracker now finishes the trace by updating the row that was
        # created on entry instead of creating a second trace record.
        self.response = self.client.update_trace(
            trace_id,
            provider=self.provider,
            status=status,
            raw_status=raw_status,
            output_text=self.output_text,
            total_tokens=self.total_tokens,
            total_cost=self.total_cost,
            latency_ms=latency_ms(self.started_at, self.ended_at),
            ended_at=to_iso(self.ended_at),
        )

    def set_output(self, output_text: str) -> None:
        # Output is stored incrementally so user code can set it whenever the
        # final agent response becomes available.
        self.output_text = output_text

    @property
    def id(self) -> str | None:
        if self.response is None:
            return None
        return str(self.response["id"])
