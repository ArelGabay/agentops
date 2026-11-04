# AgentOps V2 Local Review Guide

AgentOps is a full-stack observability platform for AI agents.

It helps developers collect and inspect:

- traces
- spans
- latency
- token usage
- cost
- evaluation scores
- errors and execution status

The current local review flow runs against the V2 project surface and shows the full telemetry loop:

```txt
AI workflow runs -> SDK reports telemetry -> backend stores it -> frontend displays it
```

AgentOps does not run the AI agent itself. The user application runs the agent, and AgentOps observes what happened.

If you want the high-level product story and engineering decisions before running the demo, read the case study:

[AgentOps Case Study](case-study.md)

---

## V2 Snapshot

Reviewers can use the exact V2 code snapshot:

```bash
git fetch --tags
git checkout v2.0.0
```

Use `main` if you want the latest post-V2 work instead of the frozen V2 release snapshot.

---

## What Is Included In V2

The V2 local review build includes:

- FastAPI backend with MVC structure
- PostgreSQL database through Docker Compose
- full-stack Docker Compose runtime for Postgres, backend, and frontend
- local Kubernetes manifests for review/testing
- verified AWS backend deployment through private ECR, EC2, and Docker Compose
- React + TypeScript frontend
- Dashboard with backend aggregation data
- Agents page with backend-backed summary data
- Tools page with honest read-only product framing
- Traces table with search and filters
- Trace details page with spans, provider names, and raw statuses
- Evaluations page with real backend data
- Integrations page with backend-backed capability state
- Settings page with persisted workspace preferences
- Lightweight Python SDK with early trace creation and nested span support
- Wrapper-based provider spans for OpenAI, Anthropic, and Gemini
- Optional LangChain callback integration
- Backend API tests
- GitHub Actions CI
- Optional live-provider smoke tests for OpenAI, Anthropic, and Gemini

---

## V2 Prerequisites

Before running the project, install:

- Docker Desktop
- Python 3.13
- Node.js 20 or newer
- npm

---

## V2 Quick Start

Use two terminals.

---

## Terminal 1: V2 Backend

From the repository root:

```bash
docker compose up -d
cd backend
source .venv/bin/activate
python -m pip install -r requirements.txt
alembic upgrade head
python -m app.utils.seed_demo_data
uvicorn app.main:app --reload
```

Expected seed output:

```txt
Seeded demo data: 5 agents, 48 traces, 148 spans, 24 evaluations.
```

Backend URL:

```txt
http://127.0.0.1:8000
```

Optional backend check:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","service":"agentops-api","version":"0.1.0"}
```

---

## Terminal 2: V2 Frontend

From the repository root:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```txt
http://127.0.0.1:5173
```

Open that URL in the browser.

---

## V2 Pages To Review

After the backend and frontend are running, review these pages.

### Dashboard

```txt
http://127.0.0.1:5173/dashboard
```

The dashboard shows:

- total traces
- success rate
- average latency
- token usage
- total cost
- status breakdown
- top agents
- recent traces
- time-series charts

The dashboard data comes from:

```txt
GET /dashboard/summary
```

---

### Traces

```txt
http://127.0.0.1:5173/traces
```

The traces page shows:

- trace rows from the backend
- search
- filters
- status badges
- latency
- token usage
- cost
- start time
- links to trace details

---

### Trace Details

Open a seeded trace:

```txt
http://127.0.0.1:5173/traces/trace-demo-support-001
```

Useful seeded trace IDs:

```txt
trace-demo-support-001
trace-demo-code-001
trace-demo-data-001
```

The trace details page shows:

- trace status
- agent ID
- start time
- duration
- token usage
- cost
- spans table
- span-level token usage and cost for wrapped provider calls
- provider names and raw provider statuses where available
- tool activity grouped into provider-requested usage and observed tool execution
- tool-call cards linked to the span that requested them
- real observed tool duration when an observed execution record is attached to that span
- provider-declared tool usage metadata when a wrapped provider returns tool-call data
- selected span details
- honest empty states for unsupported data

---

### Evaluations

```txt
http://127.0.0.1:5173/evaluations
```

The evaluations page shows:

- evaluation rows from the backend
- average score
- pass rate
- fail rate
- hallucination rate
- evaluator name
- linked trace IDs
- result filtering

---

### Agents

```txt
http://127.0.0.1:5173/agents
```

The agents page shows:

- agent summary rows from the backend
- search by agent name, ID, or environment
- aggregated trace counts
- success rate
- average latency
- last activity and last status

---

### Integrations

```txt
http://127.0.0.1:5173/integrations
```

The integrations page shows:

- backend-backed capability status
- optional SDK and LangChain support visibility
- honest unavailable states for API keys and delivery channels

---

### Tools

```txt
http://127.0.0.1:5173/tools
```

The tools page shows:

- the current scope of tool observability
- honest read-only product framing
- clearly labeled gaps where tool activity browsing is not yet surfaced

---

### Settings

```txt
http://127.0.0.1:5173/settings
```

The settings page shows:

- persisted workspace preferences
- environment and appearance defaults
- backend-backed unavailable configuration areas
- unavailable features clearly labeled as unavailable

---

## Optional SDK Demo

The SDK is how an application sends telemetry into AgentOps.

From the repository root:

```bash
cd backend
source .venv/bin/activate
pip install -e ./sdk
python sdk/demo.py
```

The demo uses the current recommended SDK path: a decorator opens the trace first, inner steps create spans while the agent is still running, and provider-aware runs can auto-capture status, raw status, tokens, and cost from the returned provider response object.

Expected output shape:

```txt
Created trace: <trace-id>
Created span: <span-id>
Created span: <span-id>
Created span: <span-id>
Created evaluation: <evaluation-id>
```

After running the SDK demo, refresh:

```txt
http://127.0.0.1:5173/traces
```

The new SDK-created telemetry should be available through the backend and visible in the product UI.

---

## Optional Verification Commands

Backend checks:

```bash
cd backend
source .venv/bin/activate
python -m compileall app sdk tests
pytest -m "not live_provider"
```

Frontend checks:

```bash
cd frontend
npm run build
npm run lint
npm run test
```

Full-stack Docker check:

```bash
docker compose build
docker compose up
```

Expected local Docker URLs:

```txt
frontend: http://127.0.0.1:8080
backend:  http://127.0.0.1:8000
```

Local Kubernetes check:

```bash
kubectl apply -f infra/k8s/
kubectl get pods -n agentops
kubectl get services -n agentops
curl http://127.0.0.1:30081/health
```

Expected local Kubernetes URLs:

```txt
frontend: http://127.0.0.1:30080
backend:  http://127.0.0.1:30081
```

AWS deployment docs live in:

```txt
infra/aws/
```

Expected backend result:

```txt
Backend tests pass. Live-provider tests are skipped or deselected unless provider env vars are configured.
```

Optional live-provider verification:

First copy the example env file if you have not already done it:

```bash
cp .env.example .env
```

Then edit `backend/.env` and replace the provider values you want to test:

```txt
AGENTOPS_BASE_URL=http://127.0.0.1:8000

OPENAI_API_KEY=replace-with-your-openai-key
OPENAI_MODEL=gpt-4.1-mini

ANTHROPIC_API_KEY=replace-with-your-anthropic-key
ANTHROPIC_MODEL=claude-sonnet-5

GEMINI_API_KEY=replace-with-your-gemini-key
GEMINI_MODEL=gemini-2.5-flash
```

You can change the model names if your provider account uses different available models.

```bash
cd backend
source .venv/bin/activate
pip install openai anthropic google-genai
set -a
source .env
set +a
pytest -m live_provider -s
```

These checks are optional and require your own provider API keys in `backend/.env`.

---

## V2 API Endpoints Used By The Review Flow

Important endpoints:

```txt
GET  /health
GET  /dashboard/summary?range=7d
GET  /dashboard/summary?range=30d
GET  /dashboard/summary?range=90d
GET  /agents/summary
GET  /traces
GET  /traces/{trace_id}
POST /traces
PATCH /traces/{trace_id}
POST /spans
GET  /evaluations
POST /evaluations
GET  /settings/summary
PUT  /settings/preferences
```

---

## V2 Scope Boundaries

AgentOps intentionally does not include:

- authentication
- hosted production deployment
- user/project isolation
- billing
- RBAC
- OpenTelemetry support
- SDK batching or offline queueing
- advanced alerting
- advanced evaluation analytics

These remain future roadmap items. The current release is focused on a polished local observability loop: ingest telemetry, store it, and make it visible in the UI.
