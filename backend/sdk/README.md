# AgentOps V2 SDK

Lightweight local Python SDK for sending traces, spans, and evaluations to the AgentOps V2 backend.

## V2 Local Development Install

From `backend/sdk`:

```bash
pip install -e .
```

This installs the SDK in editable mode, so changes inside `backend/sdk/agentops` are available immediately without reinstalling.

The SDK observes and reports telemetry. It does not run agents, orchestrate workflows, batch requests, or replace an AI framework.

## Basic Usage

```python
from agentops import AgentOpsClient, SpanTracker, TraceTracker

client = AgentOpsClient(base_url="http://127.0.0.1:8000")

def lookup_order(order_id: str) -> str:
    # This is your app logic, not SDK logic.
    return f"Order {order_id} is out for delivery."


def run_support_agent(question: str, order_id: str) -> str:
    # The trace wraps one full agent run.
    # AgentOps creates the trace as soon as this block starts.
    with TraceTracker(
        client=client,
        agent_id="agent-demo-1",
        input_text=question,
    ) as trace:
        trace_id = trace.id
        if trace_id is None:
            raise RuntimeError("Trace id was not created.")

        # This span tracks one smaller step inside the trace.
        with SpanTracker(
            client=client,
            trace_id=trace_id,
            name="Lookup Order",
            span_type="tool",
            input_text=order_id,
        ) as span:
            order_status = lookup_order(order_id)
            span.set_output(order_status)

        # This span tracks the model step that turns data into the final reply.
        with SpanTracker(
            client=client,
            trace_id=trace_id,
            name="Generate Answer",
            span_type="llm",
            input_text=question,
        ) as span:
            answer = f"Your order update: {order_status}"
            span.set_output(answer)

        # Set the final trace output before the block closes.
        # When the block ends, AgentOps updates the same trace row as finished.
        trace.set_output(answer)
        return answer


final_answer = run_support_agent(
    question="Where is my order?",
    order_id="#A1001",
)

print(final_answer)
```

In this example:

- `AgentOpsClient` sends data to the backend API
- `TraceTracker` creates the trace when the block opens and updates that same trace when the block closes
- `SpanTracker` records a smaller step inside the running trace
- the agent application still owns the actual agent logic, model calls, and workflow steps

Because the trace now exists immediately, nested `SpanTracker` blocks can attach to the live trace id while the agent is still running.

## Error Handling

The SDK raises AgentOps-specific exceptions when ingestion fails.

```python
from agentops import AgentOpsAPIError, AgentOpsClient, TraceTracker

client = AgentOpsClient(base_url="http://127.0.0.1:8000")

try:
    with TraceTracker(
        client=client,
        agent_id="missing-agent",
        input_text="Where is my order?",
    ) as trace:
        trace.set_output("Your order is out for delivery.")
except AgentOpsAPIError as error:
    print(error)
    print(error.status_code)
    print(error.path)
    print(error.detail)
```

Example output:

```txt
POST /traces failed with 404: Agent not found
```

Use `AgentOpsRequestError` for connectivity problems such as:

- backend not running
- wrong `base_url`
- request timeout or connection failure

Use `AgentOpsAPIError` when the backend responds but rejects the request, for example:

- missing parent resources such as an unknown `agent_id`
- validation failures on payload fields
- other non-success API responses

## LangChain Callback

LangChain support is optional. Install LangChain separately in the application that uses it.

```python
from agentops import AgentOpsClient
from agentops.integrations.langchain import AgentOpsLangChainCallbackHandler

client = AgentOpsClient(base_url="http://127.0.0.1:8000")
callback = AgentOpsLangChainCallbackHandler(
    client=client,
    agent_id="agent-demo-1",
)

response = chain.invoke(
    {"question": "Where is my order?"},
    config={"callbacks": [callback]},
)
```

If LangChain is not installed, the callback raises a clear `ImportError` explaining that LangChain must be installed separately.

## Live Provider Verification

The SDK also supports manual live smoke tests against real provider SDKs.

This path is for local verification only. It is not part of normal CI and it does not require the SDK itself to install provider packages by default.

From `backend/`:

```bash
source .venv/bin/activate
pip install openai anthropic google-genai
cp .env.example .env
```

Add the provider keys and model names you want to use, then run:

```bash
set -a
source .env
set +a
pytest -m live_provider -s
```

The live smoke tests verify that the SDK can:

- make a real provider call
- create a trace before nested spans begin
- store provider-aware `raw_status`
- store normalized AgentOps `status`
- preserve the provider name on trace and span records

This is the release-quality verification path for the completed V2 SDK surface.

## Scope

The SDK observes and reports telemetry. It does not run agents, orchestrate workflows, retry failed requests, batch events, or replace an AI framework.
