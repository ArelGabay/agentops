from __future__ import annotations

from typing import Any
from uuid import UUID

from agentops.client import AgentOpsClient
from agentops.utils import latency_ms, to_iso, utc_now

try:
    from langchain_core.callbacks import BaseCallbackHandler
except ImportError:
    BaseCallbackHandler = object  # type: ignore[misc,assignment]

# This callback handler observes LangChain runs and reports them to AgentOps.
# Root runs become traces, and nested runs become spans under that trace.


class AgentOpsLangChainCallbackHandler(BaseCallbackHandler):
    def __init__(
        self,
        client: AgentOpsClient,
        agent_id: str,
    ) -> None:
        if BaseCallbackHandler is object:
            raise ImportError(
                "LangChain is not installed. Install LangChain separately to use "
                "AgentOpsLangChainCallbackHandler."
            )

        self.client = client
        self.agent_id = agent_id
        # These dictionaries track run state across callback events because
        # LangChain delivers start/end/error data in separate method calls.
        self.run_started_at: dict[str, Any] = {}
        self.run_inputs: dict[str, Any] = {}
        self.run_names: dict[str, str] = {}
        self.run_parent_ids: dict[str, str | None] = {}
        self.root_run_ids: dict[str, str] = {}
        self.trace_ids: dict[str, str] = {}
        self.pending_span_payloads: dict[str, list[dict[str, Any]]] = {}

    def on_chain_start(
        self,
        serialized: dict[str, Any] | None,
        inputs: dict[str, Any],
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> None:
        run_key = str(run_id)
        parent_key = str(parent_run_id) if parent_run_id else None

        # Each run records enough context here so later end/error callbacks
        # can build the final trace or span payload.
        self.run_started_at[run_key] = utc_now()
        self.run_inputs[run_key] = inputs
        self.run_names[run_key] = self._run_name(serialized)
        self.run_parent_ids[run_key] = parent_key
        self.root_run_ids[run_key] = (
            self.root_run_ids.get(parent_key, parent_key) if parent_key else run_key
        )

    def on_chain_end(
        self,
        outputs: dict[str, Any],
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        run_key = str(run_id)
        started_at = self.run_started_at.pop(run_key, utc_now())
        inputs = self.run_inputs.pop(run_key, {})
        run_name = self.run_names.pop(run_key, "LangChain run")
        parent_key = self.run_parent_ids.pop(run_key, None)
        root_key = self.root_run_ids.pop(run_key, run_key)
        ended_at = utc_now()

        if parent_key is None:
            # The root LangChain run becomes the trace. Only after we have the
            # backend trace id can any queued child spans be flushed.
            trace = self.client.create_trace(
                agent_id=self.agent_id,
                status="success",
                input_text=str(inputs),
                output_text=str(outputs),
                latency_ms=latency_ms(started_at, ended_at),
                started_at=to_iso(started_at),
                ended_at=to_iso(ended_at),
            )
            self.trace_ids[run_key] = str(trace["id"])
            self._flush_pending_spans(run_key)
            return

        # Nested runs become spans under the already-known root trace.
        self._create_or_queue_span(
            root_key=root_key,
            payload={
                "name": run_name,
                "span_type": "chain",
                "status": "success",
                "input_text": str(inputs),
                "output_text": str(outputs),
                "latency_ms": latency_ms(started_at, ended_at),
                "started_at": to_iso(started_at),
                "ended_at": to_iso(ended_at),
            },
        )

    def on_chain_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        run_key = str(run_id)
        started_at = self.run_started_at.pop(run_key, utc_now())
        inputs = self.run_inputs.pop(run_key, {})
        run_name = self.run_names.pop(run_key, "LangChain run")
        parent_key = self.run_parent_ids.pop(run_key, None)
        root_key = self.root_run_ids.pop(run_key, run_key)
        ended_at = utc_now()

        if parent_key is None:
            # A failing root run still becomes the trace so the backend records
            # the top-level failure and any queued child spans can be attached.
            trace = self.client.create_trace(
                agent_id=self.agent_id,
                status="error",
                input_text=str(inputs),
                output_text=str(error),
                latency_ms=latency_ms(started_at, ended_at),
                started_at=to_iso(started_at),
                ended_at=to_iso(ended_at),
            )
            self.trace_ids[run_key] = str(trace["id"])
            self._flush_pending_spans(run_key)
            return

        # Nested failures still report as spans so the trace detail page can
        # show which step broke inside the larger run.
        self._create_or_queue_span(
            root_key=root_key,
            payload={
                "name": run_name,
                "span_type": "chain",
                "status": "error",
                "input_text": str(inputs),
                "output_text": str(error),
                "latency_ms": latency_ms(started_at, ended_at),
                "started_at": to_iso(started_at),
                "ended_at": to_iso(ended_at),
            },
        )

    def _create_or_queue_span(
        self,
        root_key: str,
        payload: dict[str, Any],
    ) -> None:
        trace_id = self.trace_ids.get(root_key)

        if trace_id is None:
            # Child callbacks can finish before the root trace exists, so their
            # span payloads wait here until the trace id is available.
            self.pending_span_payloads.setdefault(root_key, []).append(payload)
            return

        self.client.create_span(trace_id=trace_id, **payload)

    def _flush_pending_spans(self, root_key: str) -> None:
        trace_id = self.trace_ids.get(root_key)

        if trace_id is None:
            return

        # Once the root trace exists, any child span payloads collected earlier
        # can be sent in the original callback order.
        pending_payloads = self.pending_span_payloads.pop(root_key, [])

        for payload in pending_payloads:
            self.client.create_span(trace_id=trace_id, **payload)

    def _run_name(self, serialized: dict[str, Any] | None) -> str:
        # LangChain serializes names in a few different shapes, so this helper
        # chooses the best available label for the AgentOps timeline.
        if serialized is None:
            return "LangChain run"

        name = serialized.get("name")

        if isinstance(name, str) and name:
            return name

        serialized_id = serialized.get("id")

        if isinstance(serialized_id, list) and serialized_id:
            return str(serialized_id[-1])

        return "LangChain run"
