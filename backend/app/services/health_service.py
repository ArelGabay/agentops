from app.schemas.health_schema import HealthResponse

# This service returns the lightweight health payload used by uptime checks
# and quick local sanity tests.


def get_health_status() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="agentops-api",
        version="0.1.0",
    )
