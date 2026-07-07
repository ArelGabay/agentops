# AgentOps SDK

Lightweight local Python SDK for sending traces, spans, and evaluations to the AgentOps backend.

## Local Development Install

From `backend/sdk`:

```bash
pip install -e .
```

This installs the SDK in editable mode, so changes inside `backend/sdk/agentops` are available immediately without reinstalling.

The SDK observes and reports telemetry. It does not run agents, orchestrate workflows, batch requests, or replace an AI framework.

## Basic Usage

```python
from agentops import (
    AgentOpsClient,
    SpanTracker,
    configure,
    get_current_trace_id,
    observe_agent,
)
from openai import OpenAI

client = AgentOpsClient(base_url="http://127.0.0.1:8000")
configure(base_url=client.base_url)
openai_client = OpenAI()

def lookup_order(order_id: str) -> str:
    # This is your app logic, not SDK logic.
    return f"Order {order_id} is out for delivery."


@observe_agent(
    agent_id="agent-demo-1",
    provider="openai",
    response_arg="response",
)
def run_support_agent(question: str, order_id: str):
    # The decorator creates the trace before this function starts running.
    trace_id = get_current_trace_id()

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
        response = openai_client.responses.create(
            model="gpt-4.1-mini",
            input=f"{question}\n\nContext: {order_status}",
        )
        span.set_output(response.output_text)

    # Returning the real provider response lets AgentOps auto-capture
    # provider, raw status, tokens, cost, and final trace output.
    return response


response = run_support_agent(
    question="Where is my order?",
    order_id="#A1001",
)

print(response.output_text)
```

In this example:

- `configure(...)` sets one shared SDK client for the decorator path
- `observe_agent(...)` creates the trace before the function runs and finishes it when the function returns
- `provider="openai"` tells the decorator which provider extractor and status adapter to use
- `response_arg="response"` makes the intended provider response object explicit in user code
- `get_current_trace_id()` lets inner code attach manual spans to the active trace
- `SpanTracker` records smaller steps inside the running trace
- returning the provider response object lets AgentOps auto-capture output text, raw status, total tokens, and total cost
- the agent application still owns the actual agent logic, model calls, and workflow steps

Because the trace now exists immediately, nested `SpanTracker` blocks can attach to the live trace id while the agent is still running.

`TraceTracker` still exists for advanced/manual control, but the decorator path is now the main recommended SDK entrypoint.

## Error Handling

The SDK raises AgentOps-specific exceptions when ingestion fails.

```python
from agentops import AgentOpsAPIError, AgentOpsClient, configure, observe_agent

client = AgentOpsClient(base_url="http://127.0.0.1:8000")
configure(base_url=client.base_url)

try:
    @observe_agent(agent_id="missing-agent")
    def run_agent(question: str) -> str:
        return "Your order is out for delivery."

    run_agent("Where is my order?")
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
- store provider-aware `total_tokens`
- store provider-aware `total_cost`
- preserve the provider name on trace and span records

If a provider model is not in the local pricing table yet, cost falls back to `None` while status, raw status, output, and tokens still continue to work.

This is the release-quality verification path for the current SDK surface.

## Scope

The SDK observes and reports telemetry. It does not run agents, orchestrate workflows, retry failed requests, batch events, or replace an AI framework.
