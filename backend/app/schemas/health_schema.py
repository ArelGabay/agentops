from pydantic import BaseModel

# This file defines the API response shape for backend health checks.

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
