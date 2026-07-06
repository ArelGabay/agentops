# AgentOps Case Study

AgentOps is a full-stack observability platform for AI agents.

It was built as a portfolio project to answer a practical product question:

How do developers understand what an AI agent actually did when a workflow becomes slow, expensive, inconsistent, or wrong?

AgentOps treats that problem as an observability problem rather than a prompt-only problem. The project focuses on collecting execution telemetry, storing it cleanly, and presenting it in a product surface that feels honest, inspectable, and useful.

## Project Overview

AgentOps helps developers inspect AI agent workflows through:

- dashboard metrics
- agent summaries
- trace timelines
- span inspection
- evaluation results
- workspace settings
- SDK-based telemetry ingestion

The system is intentionally built as a real full-stack product instead of a disconnected demo. Backend APIs, frontend pages, the database model, and the local SDK all work together around the same telemetry flow.

## Problem And Motivation

AI applications are difficult to debug because the most important failures are usually not simple crashes.

A workflow may:

- return an answer that looks valid but is wrong
- get slower over time
- use more tokens than expected
- fail only on one step inside a larger chain
- behave differently across providers or integrations

Traditional application logs do not explain those behaviors well. Developers need to see:

- the full trace of a workflow
- the individual spans inside it
- status, latency, token, and cost signals
- evaluation data that adds quality context

That is the gap AgentOps is designed to make visible.

## What The Product Includes Today

The current V2 product surface includes:

- **Dashboard** for summary metrics, status counts, top agents, recent traces, and time-range views
- **Agents** for backend-backed agent activity summaries
- **Traces** for operational trace browsing with real backend data
- **Trace Details** for deeper debugging across timeline, spans, inputs, outputs, evaluations, and attributes
- **Evaluations** for quality and scoring visibility
- **Tools** as an honest read-only surface for product framing
- **Integrations** for current capability visibility
- **Settings** for persisted workspace preferences and product capability state

The platform also includes a lightweight Python SDK that reports telemetry to the backend and an optional LangChain callback integration for framework-based workflows.

## How The System Works

AgentOps follows a simple product loop:

```txt
AI workflow runs -> SDK reports telemetry -> backend stores it -> frontend displays it
```

The backend is built with FastAPI, PostgreSQL, SQLAlchemy, and an MVC-style structure. Its role is to ingest and serve telemetry cleanly:

- routes register API endpoints
- controllers handle request/response flow
- services own application logic
- repositories isolate persistence logic

The frontend is built with React, TypeScript, and React Query. Its job is to turn stored telemetry into a product experience that is easy to scan and inspect.

The SDK is intentionally narrow. It does not run agents or orchestrate workflows. It observes what happened, captures timing and status data, and sends telemetry to the backend API.

## Key Engineering Decisions

### 1. Build a real product surface, not a fake demo

A major design choice in V2 was to make every visible page and action honest.

Instead of showing placeholder navigation or fake controls, the project either:

- wired a surface to real backend data
- marked it clearly unavailable
- or hid it until the surface became real

That keeps the product credible and makes the project feel more intentional.

### 2. Keep backend boundaries clean

The backend uses a readable MVC-inspired structure because this project is meant to demonstrate architecture judgment, not only features.

That structure makes it easier to explain:

- where business logic belongs
- how request validation flows into persistence
- how API behavior can evolve without collapsing into route-level logic

### 3. Treat observability data as a product model

The project does not stop at storing traces. It models related concerns that matter in real AI workflows:

- spans within traces
- evaluation results
- token and cost visibility
- normalized statuses with preserved raw provider status
- dashboard aggregation over selectable time ranges

This makes AgentOps feel closer to a real internal tooling product than a single-endpoint API exercise.

### 4. Keep the SDK simple on purpose

The SDK is intentionally lightweight.

It supports:

- trace tracking
- span tracking
- API submission
- optional LangChain integration
- provider-aware status adapters for major providers
- live verification against real OpenAI, Anthropic, and Gemini calls

It does not yet try to solve batching, retries, offline queues, OpenTelemetry, or broad automatic instrumentation. That tradeoff keeps the SDK understandable while still showing strong product direction.

## Challenges And Tradeoffs

### Honest scope over inflated scope

One of the main challenges in a portfolio project like this is resisting the urge to over-promise.

AgentOps avoids pretending that unfinished product areas are complete. Some surfaces are deliberately read-only, and some capabilities are explicitly marked unavailable. That choice is less flashy than fake completeness, but it results in a more trustworthy product.

### Production-inspired, not production-maximal

The project uses patterns that are realistic in a production setting:

- migrations
- typed frontend API flows
- backend tests
- CI
- SDK error handling

At the same time, it avoids scope that would blur the project’s focus, such as billing, enterprise auth, large-scale infrastructure, or deployment productization.

### Local demo quality matters

Because the project is recruiter-facing, the local experience matters almost as much as the architecture.

That is why AgentOps includes:

- seeded demo data
- a completed V2 local review guide
- screenshots
- CI verification

The goal is to make the project easy to review without needing the reviewer to reverse-engineer the setup.

## Why This Project Is Strong Engineering Portfolio Work

AgentOps demonstrates more than isolated coding tasks. It shows:

- full-stack product thinking
- clean backend architecture
- typed frontend data flow
- database and API design
- testing discipline
- documentation quality
- realistic AI infrastructure concerns

It also shows decision-making. The project is intentionally scoped to be polished and coherent, rather than sprawling and half-finished.

## Current V2 Scope

V2 is about making the product feel complete within its intended boundaries.

That includes:

- dependable ingestion flows
- stronger tests and validation
- a cleaner and more honest frontend surface
- better debugging depth
- improved documentation and portfolio presentation
- real provider-backed verification for the main SDK ingestion path

V2 is not trying to become a hosted commercial platform yet. Authentication, billing, advanced SDK delivery guarantees, and deployment productization remain future work.

## What Comes After V2

The next stage is V3, and it starts from a clear product goal instead of a vague future bucket.

The first completed step is decorator-based trace tracking, which removes `with TraceTracker(...)` from the main recommended SDK path and makes real app instrumentation easier to adopt.

The next V3 direction is to capture more provider telemetry automatically, especially raw status, tokens, and cost, while keeping the SDK simple enough for a portfolio reviewer to understand quickly.

Later V3 work can build on that stronger SDK foundation with lower-code span helpers, richer trace details, and deeper analytics without jumping too early into hosted-product concerns.
