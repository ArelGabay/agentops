from types import TracebackType
from typing import Any, Self

from agentops.client import AgentOpsClient
from agentops.utils import latency_ms, to_iso, utc_now
from agentops.status_adapters import adapt_provider_status

# SpanTracker is the smaller SDK context manager used for one step inside
# a larger trace, such as an LLM call or tool lookup.


class SpanTracker:
    def __init__(
        self,
        client: AgentOpsClient,
        trace_id: str,
        name: str,
        span_type: str,
        input_text: str | None = None,
        provider: str | None = None,
        raw_status: str | None = None,
    ) -> None:
        self.client = client
        self.trace_id = trace_id
        self.name = name
        self.span_type = span_type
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
        # The span is created as soon as the block starts so nested tool
        # tracking can attach to a real span id while work is still running.
        self.started_at = utc_now()

        initial_status = "in-progress"
        initial_raw_status = self.raw_status if self.provider and self.raw_status else None

        self.response = self.client.create_span(
            trace_id=self.trace_id,
            name=self.name,
            span_type=self.span_type,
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

        # Error exits override everything else. Otherwise, provider-aware
        # tracking can translate raw provider statuses before success fallback.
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

        span_id = self.id
        if span_id is None:
            raise RuntimeError("Span id is missing before span finalization.")

        # The tracker now finishes the span by updating the row that was
        # created on entry instead of creating a second span record.
        self.response = self.client.update_span(
            span_id,
            provider=self.provider,
            status=status,
            raw_status=raw_status,
            input_text=self.input_text,
            output_text=self.output_text,
            total_tokens=self.total_tokens,
            total_cost=self.total_cost,
            latency_ms=latency_ms(self.started_at, self.ended_at),
            ended_at=to_iso(self.ended_at),
        )

    def set_output(self, output_text: str) -> None:
        # Output is stored separately so callers can attach the final step
        # result right before the span closes.
        self.output_text = output_text

    @property
    def id(self) -> str | None:
        if self.response is None:
            return None
        return str(self.response["id"])
