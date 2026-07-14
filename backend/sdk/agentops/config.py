from collections.abc import Callable
from contextvars import ContextVar
from functools import wraps
from inspect import signature
from datetime import UTC, datetime
from typing import Any

from agentops.client import AgentOpsClient
from agentops.provider_extractors import extract_provider_status
from agentops.status_adapters import adapt_provider_status
from agentops.trackers import TraceTracker

# The decorator path needs one shared default client so app code can call
# configure(...) once instead of passing a client into every traced function.
_default_client: AgentOpsClient | None = None
# Decorated code can read the active trace id from this context while one
# observed function is running. That keeps manual spans possible for now.
_current_trace_id: ContextVar[str | None] = ContextVar(
    "agentops_current_trace_id",
    default=None,
)

# Provider wrappers can store the active span id here so tool decorators
# know which provider span they belong to while that span is running.
_current_span_id: ContextVar[str | None] = ContextVar(
    "agentops_current_span_id",
    default=None,
)
_recent_tool_results: ContextVar[dict[str, dict[str, Any]]] = ContextVar(
    "agentops_recent_tool_results",
    default={},
)


# configure(...) is the one-time SDK setup step for the low-code path.
# It creates and stores the default client used by observe_agent(...).
def configure(*, base_url: str = "http://127.0.0.1:8000") -> AgentOpsClient:
    global _default_client

    _default_client = AgentOpsClient(base_url=base_url)
    return _default_client


# This helper keeps the error message in one place when a user forgets to
# call configure(...) before using the decorator.
def get_configured_client() -> AgentOpsClient:
    if _default_client is None:
        raise RuntimeError(
            "AgentOps is not configured. Call configure(...) before using observe_agent(...)."
        )
    
    return _default_client


# This helper lets decorated code attach manual spans to the trace that the
# decorator already created for the current function run.
def get_current_trace_id() -> str:
    trace_id = _current_trace_id.get()
    if trace_id is None:
        raise RuntimeError(
            "No active AgentOps trace. Use get_current_trace_id() inside observe_agent(...)."
        )

    return trace_id


def get_current_span_id() -> str:
    span_id = _current_span_id.get()
    if span_id is None:
        raise RuntimeError(
            "No active AgentOps span. Use get_current_span_id() inside an observed provider span."
        )

    return span_id


# observe_agent(...) will become the main V3 SDK entrypoint.
# It wraps one normal Python function and turns that function run into a trace.
def observe_agent(
    agent_id: str,
    provider: str | None = None,
    response_arg: str | None = None,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            client = get_configured_client()
            # The decorator reuses the existing TraceTracker so we do not
            # duplicate trace lifecycle logic in two different places.
            input_text = _format_inputs(args, kwargs)

            _ = response_arg

            tracker = TraceTracker(
                client=client,
                agent_id=agent_id,
                provider=provider,
                input_text=input_text,
            )

            tracker.__enter__()
            trace_id = tracker.id
            if trace_id is None:
                raise RuntimeError("Trace id is missing after decorator trace creation.")

            trace_id_token = _current_trace_id.set(trace_id)
            tool_results_token = _recent_tool_results.set({})

            try:
                result = func(*args, **kwargs)
            except Exception as error:
                # If user code fails, we still close the trace and mark it as
                # an error before re-raising the original exception.
                tracker.__exit__(type(error), error, error.__traceback__)
                raise
            finally:
                _recent_tool_results.reset(tool_results_token)
                _current_trace_id.reset(trace_id_token)

            # A normal return means the trace can be finalized as a successful run.
            telemetry = getattr(result, "_agentops_telemetry", None)

            if telemetry is not None:
                adapted = adapt_provider_status(
                    telemetry["provider"],
                    telemetry["raw_status"],
                )

                tracker.provider = telemetry["provider"]
                tracker.raw_status = telemetry["raw_status"]
                tracker.status = adapted["status"]
                tracker.output_text = telemetry["output_text"]
                tracker.total_tokens = telemetry["total_tokens"]
                tracker.total_cost = telemetry["total_cost"]
            elif provider is not None:
                extracted = extract_provider_status(provider, result)
                adapted = adapt_provider_status(provider, extracted["raw_status"])

                tracker.provider = provider
                tracker.raw_status = extracted["raw_status"]
                tracker.status = adapted["status"]
                tracker.output_text = extracted["output_text"]
                tracker.total_tokens = extracted["total_tokens"]
                tracker.total_cost = extracted["total_cost"]
            else:
                tracker.output_text = _format_output(result)

            tracker.__exit__(None, None, None)
            return result

        return wrapped
    
    return decorator


def observe_tool(name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            trace_id = peek_current_trace_id()
            if trace_id is None:
                return func(*args, **kwargs)

            span_id = peek_current_span_id()

            client = get_configured_client()
            started_at = datetime.now(UTC)
            input_text = _format_inputs(args, kwargs)

            try:
                result = func(*args, **kwargs)
            except Exception as error:
                ended_at = datetime.now(UTC)
                latency_ms = int((ended_at - started_at).total_seconds() * 1000)

                client.create_tool_call(
                    trace_id=trace_id,
                    span_id=span_id,
                    tool_name=name,
                    tool_call_source="observed",
                    input_payload=input_text,
                    output_payload=str(error),
                    status="error",
                    latency_ms=latency_ms,
                )
                _store_observed_tool_result(
                    name,
                    input_payload=input_text,
                    output_payload=str(error),
                    status="error",
                    latency_ms=latency_ms,
                )
                raise

            ended_at = datetime.now(UTC)
            latency_ms = int((ended_at - started_at).total_seconds() * 1000)

            client.create_tool_call(
                trace_id=trace_id,
                span_id=span_id,
                tool_name=name,
                tool_call_source="observed",
                input_payload=input_text,
                output_payload=_format_output(result),
                status="success",
                latency_ms=latency_ms,
            )
            _store_observed_tool_result(
                name,
                input_payload=input_text,
                output_payload=_format_output(result),
                status="success",
                latency_ms=latency_ms,
            )
            return result

        return wrapped

    return decorator


def _format_inputs(args: tuple[Any, ...], kwargs: dict[str, Any]) -> str | None:
    if not args and not kwargs:
        return None
    
    parts: list[str] = []

    if args:
        parts.append(f"args={repr(args)}")
    
    if kwargs:
        parts.append(f"kwargs={repr(kwargs)}")
    
    return ", ".join(parts)


def _format_output(result: Any) -> str | None:
    if result is None:
        return None

    if isinstance(result, str):
        return result

    return repr(result)


def peek_current_trace_id() -> str | None:
    return _current_trace_id.get()


def peek_current_span_id() -> str | None:
    return _current_span_id.get()


def _store_observed_tool_result(
    tool_name: str,
    *,
    input_payload: str | None,
    output_payload: str | None,
    status: str,
    latency_ms: int | None,
) -> None:
    tool_results = dict(_recent_tool_results.get())
    tool_results[tool_name] = {
        "input_payload": input_payload,
        "output_payload": output_payload,
        "status": status,
        "latency_ms": latency_ms,
    }
    _recent_tool_results.set(tool_results)


def _consume_observed_tool_result(tool_name: str) -> dict[str, Any] | None:
    tool_results = dict(_recent_tool_results.get())
    tool_result = tool_results.pop(tool_name, None)
    _recent_tool_results.set(tool_results)
    return tool_result
