# AgentOps V2 Backend

FastAPI backend for the AgentOps V2 observability platform.

This backend is responsible for:

- ingesting traces, spans, and evaluations
- storing telemetry in PostgreSQL
- serving summary and detail read APIs for the frontend
- exposing settings and capability state used by the product UI

## V2 Local Backend Setup

From the `backend/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

The API runs at:

```txt
http://127.0.0.1:8000
```

## Environment Notes

The backend reads CORS origins from `CORS_ALLOW_ORIGINS`.

For local development:

```env
CORS_ALLOW_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
```

For Docker Compose, the frontend runs on port `8080`, so Compose adds those origins too.

For AWS, use the CloudFront or custom frontend domain:

```env
CORS_ALLOW_ORIGINS=https://replace-with-cloudfront-domain.cloudfront.net
```

## Health Check

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","service":"agentops-api","version":"0.1.0"}
```

## Backend Docker Image

From the repository root:

```bash
docker build -t agentops-backend:local ./backend
```

Run the full local stack from the repository root:

```bash
docker compose build
docker compose up
```

Then run migrations inside the backend container:

```bash
docker compose exec backend alembic upgrade head
```

## Dashboard Summary

Get dashboard metrics, status counts, top agents, recent traces, and daily time-series data with `GET /dashboard/summary`.

```bash
curl http://127.0.0.1:8000/dashboard/summary
```

By default, the dashboard summary uses the 7 day V2 view. It also accepts `range=30d` and `range=90d`.

```bash
curl "http://127.0.0.1:8000/dashboard/summary?range=30d"
```

## Settings APIs

Get the current application summary and persisted workspace preferences with `GET /settings/summary`.

```bash
curl http://127.0.0.1:8000/settings/summary
```

Update persisted workspace preferences with `PUT /settings/preferences`.

```bash
curl -X PUT http://127.0.0.1:8000/settings/preferences \
  -H "Content-Type: application/json" \
  -d '{
    "workspace_name": "AgentOps Demo",
    "timezone": "Asia/Jerusalem",
    "theme_preference": "dark",
    "accent_color": "emerald"
  }'
```

The settings API is intentionally narrow in V2. It persists workspace preferences and returns capability state, but it does not yet implement authentication, API key workflows, or notification delivery.

## Trace Ingestion

Create a trace with `POST /traces`.

The request must reference an existing `agent_id` from the `agents` table.

Known provider-style aliases such as `completed`, `failed`, `pending`, `queued`, and `cancelled` are normalized into the API's internal status set. When an alias is used, the response also includes `raw_status` with the original incoming value.
If the caller already knows the upstream provider, it can also include `provider` so the trace details view can show whether the run came from OpenAI, Anthropic, Gemini, or another integration.

```bash
curl -X POST http://127.0.0.1:8000/traces \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "agent-demo-1",
    "status": "success",
    "input_text": "Where is my order?",
    "output_text": "Your order has been delivered.",
    "latency_ms": 1420,
    "total_tokens": 2341,
    "total_cost": 0.081,
    "started_at": "2026-05-21T12:00:00Z",
    "ended_at": "2026-05-21T12:00:01Z"
  }'
```

The response returns the created trace, including its generated `id`, `created_at` timestamp, normalized `status`, and `raw_status` when the original provider value differs.

Update an existing trace with `PATCH /traces/<trace-id>`.

This is used by the SDK to start a trace first, create spans while work is still running, and then finalize the parent trace afterward.

```bash
curl -X PATCH http://127.0.0.1:8000/traces/<trace-id> \
  -H "Content-Type: application/json" \
  -d '{
    "status": "success",
    "raw_status": "completed",
    "output_text": "Your order has been delivered.",
    "latency_ms": 1420,
    "ended_at": "2026-05-21T12:00:01Z"
  }'
```

## Span Ingestion

Create a span with `POST /spans`.

Update an existing span with `PATCH /spans/{span_id}`.

The request must reference an existing `trace_id` from the `traces` table.

Span ingestion follows the same status behavior as traces: common provider aliases are normalized, while the original incoming value is preserved in `raw_status`.
Spans can also include `provider` so provider-specific steps remain visible in trace details.

```bash
curl -X POST http://127.0.0.1:8000/spans \
  -H "Content-Type: application/json" \
  -d '{
    "trace_id": "existing-trace-id",
    "name": "LLM Call",
    "span_type": "llm",
    "status": "success",
    "input_text": "Where is my order?",
    "output_text": "Your order has been delivered.",
    "latency_ms": 980,
    "started_at": "2026-05-21T12:00:00Z",
    "ended_at": "2026-05-21T12:00:01Z"
  }'
```

The response returns the created span, including its generated `id`, `created_at` timestamp, normalized `status`, and `raw_status` when present.

## Evaluation Ingestion

Create an evaluation with `POST /evaluations`.

The request must reference an existing `trace_id` from the `traces` table. Evaluation `score` and `hallucination_score` use a `0-100` scale; values outside that range are rejected by schema validation.

```bash
curl -X POST http://127.0.0.1:8000/evaluations \
  -H "Content-Type: application/json" \
  -d '{
    "trace_id": "existing-trace-id",
    "evaluator_name": "Answer Quality",
    "score": 92.5,
    "result": "pass",
    "hallucination_score": 4.0,
    "feedback": "Answer was accurate and grounded."
  }'
```

The response returns the created evaluation, including its generated `id` and `created_at` timestamp.

## Read APIs

Agent summary:

```bash
curl http://127.0.0.1:8000/agents/summary
```

Recent traces:

```bash
curl "http://127.0.0.1:8000/traces?limit=25"
```

Trace detail with spans, tool calls, and evaluations:

```bash
curl http://127.0.0.1:8000/traces/<trace-id>
```

Recent evaluations:

```bash
curl "http://127.0.0.1:8000/evaluations?limit=25"
```

List endpoints support `limit` from `1` to `100`. Missing trace details return `404`.

## Demo Data

Seed realistic local demo data for dashboards, agent summaries, trace lists, trace details, and evaluations:

```bash
source .venv/bin/activate
python -m app.utils.seed_demo_data
```

The command seeds known demo rows safely and predictably.

- first run creates the demo dataset
- rerunning without `--reset` refuses to overwrite existing demo data
- `--reset` explicitly replaces known demo rows
- `--dry-run` previews the result without writing to the database

Expected output:

```txt
Seeded demo data: 5 agents, 48 traces, 148 spans, 24 evaluations.
```

Useful options:

```bash
python -m app.utils.seed_demo_data --dry-run
python -m app.utils.seed_demo_data --reset
python -m app.utils.seed_demo_data --trace-limit 3 --reset
python -m app.utils.seed_demo_data --base-time 2026-07-01T12:00:00+00:00 --dry-run
```

## SDK Demo

The local Python SDK lives under `sdk/agentops`.

It currently supports:

- `AgentOpsClient` for `POST /traces`, `POST /spans`, `PATCH /spans/{id}`, and `POST /evaluations`
- `configure(...)`, `observe_agent(...)`, `observe_tool(...)`, and `get_current_trace_id()` for the main trace flow
- `wrap_openai(...)`, `wrap_anthropic(...)`, and `wrap_gemini(...)` for auto-created provider spans
- `SpanTracker` for manual custom steps that are not provider SDK calls
- an optional LangChain callback integration
- a local demo script that creates one trace, three spans, and one evaluation

Install the SDK in editable mode from the `backend/` directory:

```bash
source .venv/bin/activate
pip install -e ./sdk
```

Before running the demo, make sure PostgreSQL and the FastAPI backend are running. Use the demo seed command first if `agent-demo-1` does not exist yet.

```bash
python sdk/demo.py
```

The demo uses the current recommended SDK path: a decorator creates the trace before the agent function body runs, wrapped provider clients create provider spans automatically, and manual spans are kept only for custom workflow steps.

Expected output:

```txt
Created trace: <trace-id>
Created span: <span-id>
Created span: <span-id>
Created span: <span-id>
Created evaluation: <evaluation-id>
```

LangChain support is optional and must be installed separately in the application that uses it. The integration lives at `agentops.integrations.langchain` and keeps the SDK focused on observing and reporting telemetry rather than orchestrating agents.

## Live Provider Verification

AgentOps includes manual live smoke tests for real OpenAI, Anthropic, and Gemini calls.

These checks are intentionally env-gated and stay out of normal CI.

Before running them:

```bash
source .venv/bin/activate
pip install openai anthropic google-genai
cp .env.example .env
```

Fill these optional values in `.env`:

- `AGENTOPS_BASE_URL`
- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `ANTHROPIC_API_KEY`
- `ANTHROPIC_MODEL`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`

Then load the env file and run only the live smoke suite:

```bash
set -a
source .env
set +a
pytest -m live_provider -s
```

The live tests make one real low-cost provider call per enabled provider, store a trace, store multiple spans, add an evaluation, and verify that `provider`, normalized `status`, original `raw_status`, `total_tokens`, and `total_cost` are all preserved correctly.

This flow is optional for local reviewers and is intended as a release-quality verification pass for the current backend and SDK behavior.

## Database Setup

From the repository root:

```bash
docker compose up -d
docker compose ps
```

The local PostgreSQL database uses:

```txt
DATABASE_URL=postgresql+psycopg://agentops:agentops@localhost:5432/agentops
```

Local database values:

- database: `agentops`
- user: `agentops`
- password: `agentops`
- port: `5432`

## Migrations

From the `backend/` directory with the virtual environment active:

```bash
alembic upgrade head
```

Current schema tables:

- `agents`
- `traces`
- `spans`
- `evaluations`
- `tool_calls`

## Architecture

The backend follows the MVC rules from `AGENTS.md`:

- `routes/` registers endpoints and calls controllers.
- `controllers/` handle request/response flow.
- `services/` contain application logic.
- `repositories/` isolate database access.
- `schemas/` define validation and response shapes.
- `models/` define SQLAlchemy database tables.
- `database/` contains SQLAlchemy engine, session, and base setup.
