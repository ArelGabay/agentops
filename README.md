# AgentOps

AgentOps is a full-stack AI agent observability platform for monitoring, tracing, debugging, and evaluating AI agent workflows.

The goal of the project is to help developers understand how their agents behave in production-like environments by collecting traces, spans, prompts, responses, latency, token usage, tool calls, errors, evaluation scores, and execution metadata.

This is a portfolio-grade engineering project focused on clean architecture, modern product design, and practical AI infrastructure concepts.

The best recruiter-friendly project walkthrough lives here:

[AgentOps Case Study](docs/case-study.md)

## Current Status

AgentOps V2 is complete as a polished local full-stack observability product.

Completed:

- FastAPI backend with MVC-style route, controller, service, repository, schema, and model layers
- PostgreSQL persistence for agents, traces, spans, evaluations, and tool calls
- Trace, span, evaluation, list, detail, and dashboard summary API endpoints
- React dashboard, agents, traces, trace details, evaluations, settings, tools, and integrations pages
- Typed frontend API services and React Query hooks for backend-backed data
- Dashboard aggregation endpoint with summary metrics, status counts, top agents, recent traces, and time-series data
- Local editable Python SDK package with trace/span helpers and optional LangChain callback integration
- Manual live-provider smoke tests for OpenAI, Anthropic, and Gemini through the real SDK flow
- Backend API tests and GitHub Actions CI for backend/frontend verification
- Real screenshots and mockups for portfolio presentation
- Local review guide for recruiter-friendly setup and review
- Product surface cleanup so visible navigation and actions are honest
- Provider-aware raw status capture for traces and spans with normalized app statuses
- Real dashboard range presets for 7, 30, and 90 day observability views
- Real provider verification for OpenAI, Anthropic, and Gemini through live smoke tests
- Provider-aware trace/span display in trace details

Not built yet:

- Authentication and user/project isolation
- Hosted SaaS productization
- Advanced SDK behavior such as batching, retries, OpenTelemetry, or multi-framework integrations

## V2 Local Review

The easiest way to review AgentOps V2 is to use the local review guide:

[AgentOps V2 Local Review Guide](docs/release.md)

If you want the product story and engineering decisions before running the app, start here:

[AgentOps Case Study](docs/case-study.md)

The guide includes:

- copy/paste backend and frontend setup commands
- seeded demo data instructions
- pages to review in the browser
- optional SDK demo commands
- optional live-provider verification
- expected results for the local review flow

## V2 Snapshot

After the V2 release tag is published, reviewers can fetch the exact V2 snapshot instead of using the latest `main` branch:

```bash
git fetch --tags
git checkout v2.0.0
```

Until the `v2.0.0` tag is created, `main` contains the current completed V2 code.

## Product Vision

AgentOps provides a dashboard for AI agent observability, including:

- Agent performance monitoring
- Trace timelines
- Span inspection
- Prompt and response debugging
- Tool call visibility
- Latency and token analytics
- Error tracking
- Evaluation score tracking
- Execution metadata analysis

The product direction is dark-mode-first, SaaS-like, and inspired by tools such as Datadog, Grafana, Linear, Vercel, and Stripe dashboards.

## V2 Release Scope

V2 makes AgentOps deeper, more reliable, and more product-like while keeping the project focused.

The completed V2 release includes:

- product surface completeness
- trace debugging depth
- editable real settings
- SDK developer experience
- backend ingestion validation
- safe and repeatable demo data
- frontend accessibility
- frontend data-state tests
- evaluation and trace analytics
- API and SDK documentation
- release hardening and project maintenance

V2 is not a public self-hosting guide or enterprise platform. Hosted deployment, authentication, billing, RBAC, OpenTelemetry, and large-scale infrastructure remain future productization work.

## Product Screenshots

These screenshots are captured from the current running app with backend-backed data.

<p>
  <strong>Dashboard</strong><br />
  <img src="docs/screenshots/dashboard.png" alt="AgentOps dashboard showing trace metrics, charts, status counts, and top agents" width="900" />
</p>

<p>
  <strong>Traces</strong><br />
  <img src="docs/screenshots/traces.png" alt="AgentOps traces table showing real trace rows, filters, status, latency, and costs" width="900" />
</p>

<p>
  <strong>Agents</strong><br />
  <img src="docs/screenshots/agents.png" alt="AgentOps agents page showing backend-backed agent summaries, success rates, latency, and activity" width="900" />
</p>

<p>
  <strong>Trace Details</strong><br />
  <img src="docs/screenshots/trace-details.png" alt="AgentOps trace details page showing a real trace, spans, provider metadata, raw status, evaluations, and attributes" width="900" />
</p>

<p>
  <strong>Evaluations</strong><br />
  <img src="docs/screenshots/evaluations.png" alt="AgentOps evaluations page showing real evaluation metrics and honest unsupported analytics empty states" width="900" />
</p>

<p>
  <strong>Tools</strong><br />
  <img src="docs/screenshots/tools.png" alt="AgentOps tools page showing the current read-only tool observability scope" width="900" />
</p>

<p>
  <strong>Integrations</strong><br />
  <img src="docs/screenshots/integrations.png" alt="AgentOps integrations page showing backend-backed capability state and honest unavailable setup areas" width="900" />
</p>

<p>
  <strong>Settings</strong><br />
  <img src="docs/screenshots/settings.png" alt="AgentOps settings page showing persisted workspace preferences and product configuration" width="900" />
</p>

## MVP Scope

### Backend

- FastAPI backend
- MVC-style architecture
- Health check endpoint
- PostgreSQL database
- SQLAlchemy models
- Alembic migrations
- Trace ingestion API
- Span ingestion API
- Evaluation ingestion API
- Trace list and trace detail APIs
- Evaluation list API
- Dashboard summary aggregation API

### Frontend

- Dashboard page
- Agents page
- Tools page
- Traces list page
- Trace details page
- Evaluations page
- Integrations page
- Settings page
- Real backend data wiring for dashboard, traces, trace details, and evaluations
- Honest loading, error, empty, and unsupported-data states

### SDK

- Lightweight Python SDK
- Editable local install with `pip install -e ./sdk`
- Trace start/finalize tracking with nested spans during the run
- Basic span tracking
- Latency measurement
- Telemetry submission to the backend API
- Local demo script
- Optional LangChain callback integration
- Manual live-provider verification for OpenAI, Anthropic, and Gemini

## Tech Stack

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- React Query
- lucide-react

### Backend

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic

### Development

- Docker Compose
- GitHub Actions

## Repository Structure

```txt
agentops/
  backend/       FastAPI backend
  docs/          planned architecture and database documentation
  frontend/      React TypeScript frontend
  mockups/       UI reference screenshots
  AGENTS.md      project instructions and architecture rules
  README.md      project documentation
  LICENSE
```

Backend structure:

```txt
backend/
  app/
    main.py       FastAPI application entrypoint
    routes/       endpoint registration
    controllers/  request/response flow
    services/     application logic
    repositories/ persistence access
    schemas/      validation and response shapes
    models/       database entities
    config/       app configuration
    database/     SQLAlchemy database setup
    middleware/   future middleware
    utils/        shared backend helpers
  sdk/            local Python SDK package and examples
```

Frontend structure:

```txt
frontend/
  src/
    app/          routing and app providers
    layouts/      shared page shells
    pages/        route-level views
    components/   reusable UI and layout components
    hooks/        reusable frontend logic
    services/     API communication
    store/        future client state helpers
    types/        shared TypeScript types
    utils/        formatting and frontend helpers
    styles/       shared style assets
```

## V2 Frontend Setup

From the repository root:

```bash
cd frontend
npm install
npm run dev
```

The local frontend dev server runs at:

```txt
http://127.0.0.1:5173/
```

Useful frontend commands:

```bash
npm run dev
npm run build
npm run lint
npm run test
```

## V2 Backend Setup

From the repository root:

```bash
docker compose up -d
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

For normal local review, copy `.env.example` into a real local env file:

```bash
cp .env.example .env
```

The default values in the new `backend/.env` file are enough for the normal local demo.

For optional live-provider checks, edit `backend/.env` and replace the provider placeholders you want to test:

```txt
AGENTOPS_BASE_URL=http://127.0.0.1:8000

OPENAI_API_KEY=replace-with-your-openai-key
OPENAI_MODEL=gpt-4.1-mini

ANTHROPIC_API_KEY=replace-with-your-anthropic-key
ANTHROPIC_MODEL=claude-sonnet-5

GEMINI_API_KEY=replace-with-your-gemini-key
GEMINI_MODEL=gemini-2.5-flash
```

You can change the model names if your account uses different available models.

The local backend API runs at:

```txt
http://127.0.0.1:8000
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","service":"agentops-api","version":"0.1.0"}
```

Useful read endpoints:

```txt
GET /dashboard/summary?range=7d
GET /dashboard/summary?range=30d
GET /dashboard/summary?range=90d
GET /agents/summary
GET /settings/summary
GET /traces?limit=100
GET /traces/{trace_id}
GET /evaluations?limit=100
```

Update workspace preferences:

```txt
PUT /settings/preferences
```

Create a trace:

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

For local testing, the `agent_id` must already exist in the `agents` table.

Create a span:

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

For local testing, the `trace_id` must already exist in the `traces` table.

Create an evaluation:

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

For local testing, the `trace_id` must already exist in the `traces` table. Evaluation `score` and `hallucination_score` use a `0-100` scale.

Database:

```txt
DATABASE_URL=postgresql+psycopg://agentops:agentops@localhost:5432/agentops
```

Current database tables:

- `agents`
- `traces`
- `spans`
- `evaluations`
- `tool_calls`

## Demo Data

Seed realistic local demo data from the `backend/` directory:

```bash
cd backend
source .venv/bin/activate
python -m app.utils.seed_demo_data
```

The command seeds known demo agents, traces, spans, and evaluations for dashboards, trace details, and screenshots.

Default behavior is safe:

- if no demo data exists, it creates the demo dataset
- if demo data already exists, it refuses to overwrite it unless `--reset` is provided
- `--dry-run` previews the dataset without writing to the database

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

## V2 SDK Demo

The local SDK lives under `backend/sdk/agentops`.

Install it locally in editable mode from the `backend/` directory:

```bash
cd backend
source .venv/bin/activate
pip install -e ./sdk
```

Before running the SDK demo, make sure PostgreSQL and the backend API are running. Use the demo seed command first if `agent-demo-1` does not exist yet.

```bash
cd backend
source .venv/bin/activate
python sdk/demo.py
```

The demo simulates the V2 SDK flow: one trace opens, three spans run inside it, the trace finalizes, and one rule-based evaluation is stored.

Expected output:

```txt
Created trace: <trace-id>
Created span: <span-id>
Created span: <span-id>
Created span: <span-id>
Created evaluation: <evaluation-id>
```

The SDK also includes an optional LangChain callback integration under `agentops.integrations.langchain`. LangChain is not installed by default; install it separately in the application that uses it. The callback is intentionally lightweight and reports LangChain run events to the backend without adding batching, retries, OpenTelemetry, or automatic global instrumentation.

## Architecture Principles

AgentOps is designed to use MVC architecture on the backend.

Backend responsibilities will be separated as:

- Routes register endpoints and connect requests to controllers
- Controllers manage request and response flow
- Services contain application and business logic
- Repositories isolate persistence and database access
- Models define database entities
- Schemas define validation and serialization

Frontend responsibilities are separated as:

- Pages compose route-level views
- Layouts define shared application shells
- Components handle reusable presentation UI
- Hooks contain reusable frontend logic
- Services handle API communication
- Types define shared TypeScript contracts

The project favors simple, readable, beginner-friendly architecture that can scale without becoming over-engineered.

## Mockups

The `mockups/` folder contains the visual reference screenshots for the frontend.

Current mockups include:

- Dashboard
- Trace list
- Trace details
- Evaluations
- Settings
- Reusable UI components

These mockups are the primary design reference for layout, spacing, component patterns, and dark-mode SaaS styling.

## Current Version Goal

The current released version is V2.

V2 is complete, intentional, and recruiter-ready without pretending to be a fully commercial SaaS platform yet.

The V2 goal was to:

- make every visible product surface feel real and honest
- deepen debugging and observability workflows
- improve reliability through stronger tests and validation
- strengthen documentation and portfolio presentation
- finish with a clear release milestone instead of an endless feature stream

V2 is complete because the app feels finished in its current scope, the SDK and backend workflows are dependable, and the remaining future ideas clearly belong after V2 rather than as unfinished V2 work.

## V2 Milestones

- [x] Product surface cleanup and navigation honesty
- [x] Trace detail tabs for input, output, and attributes
- [x] Settings persistence and editable workspace preferences
- [x] SDK error reporting and developer-friendly ingestion failures
- [x] Backend ingestion validation and status normalization
- [x] Demo data reset safeguards and seed customization
- [x] Frontend accessibility and keyboard navigation pass
- [x] Test coverage expansion for frontend data states
- [x] Trace and evaluation analytics improvements
- [x] Agents page read-only overview
- [x] Read-only tools and integrations overview
- [x] Settings API tests and validation coverage
- [x] API and SDK documentation polish
- [x] Provider-aware raw status capture and mapping
- [x] Dashboard time-range filters and comparisons
- [x] Provider-specific status adapters for OpenAI, Claude, and Gemini
- [x] Portfolio case study write-up
- [x] Selective explanatory comments for complex code paths
- [x] Live provider verification for OpenAI, Claude, and Gemini
- [x] **V2 release hardening and sign-off**

## Release State

V2 is complete.

## V3 Goal

V3 focuses on making AgentOps much easier to adopt in real apps. The main goal is to reduce SDK boilerplate, automatically capture richer provider telemetry such as raw status, tokens, and cost, and turn that richer telemetry into a stronger debugging and observability product surface.

## V3 Milestones

- [ ] **Decorator-based trace tracking**
- [ ] **Provider auto-capture for status, tokens, and cost**
- [ ] **Low-code span helpers**
- [ ] **Provider wrappers for OpenAI, Anthropic, and Gemini**
- [ ] **Tool-call capture as a first-class surface**
- [ ] **Trace details upgrade**
- [ ] **Analytics upgrade**
- [ ] **SDK delivery hardening**
- [ ] **More framework integrations**
- [ ] **V3 release hardening and sign-off**

V3 stays portfolio-first and locally easy to review. Authentication, billing, and hosted SaaS boundaries remain later work.

## Project Philosophy

AgentOps is built as a focused, production-inspired AI observability product.

The project prioritizes:

- clean full-stack architecture
- real backend-backed product behavior
- readable MVC backend boundaries
- typed frontend API flows
- practical SDK telemetry ingestion
- honest UI states instead of fake data
- strong local demo quality
- incremental engineering milestones

The goal is to make AgentOps deeper and more realistic over time without adding complexity just to look advanced.

Post-V2 work will be planned separately. AgentOps intentionally avoids premature enterprise complexity until the product needs it.

Out of scope for the near term:

- Microservices
- Kafka
- Kubernetes
- Billing
- Advanced RBAC
- Hosted multi-tenant SaaS infrastructure
- OpenTelemetry integration
- Distributed tracing
- Large-scale ingestion pipelines
- Multi-framework SDK support

The priority is to demonstrate strong full-stack fundamentals, clean architecture, thoughtful product design, and practical understanding of AI agent observability.
