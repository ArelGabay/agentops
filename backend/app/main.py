from fastapi import FastAPI
from app.config.settings import settings
from fastapi.middleware.cors import CORSMiddleware

from app.routes import (
    dashboard_router,
    agent_router,
    health_router,
    evaluation_router,
    span_router,
    trace_router,
    settings_router,
    tool_call_router,
)

# This file builds the FastAPI app and registers the API routes.

app = FastAPI(
    title="AgentOps API",
    version="0.1.0",
    description="Backend API for the AgentOps observability platform.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(dashboard_router)
app.include_router(agent_router)
app.include_router(trace_router)
app.include_router(span_router)
app.include_router(tool_call_router)
app.include_router(evaluation_router)
app.include_router(settings_router)
