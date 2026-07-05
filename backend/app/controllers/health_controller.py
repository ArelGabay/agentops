from app.schemas.health_schema import HealthResponse
from app.services.health_service import get_health_status

# This controller exposes the health service through a tiny API-facing function.


def health_check() -> HealthResponse:
    return get_health_status()
