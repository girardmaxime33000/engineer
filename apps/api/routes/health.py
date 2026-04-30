"""Health and readiness check endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

from packages.core.config import get_settings

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response payload."""

    status: str
    app: str
    version: str
    environment: str


class ReadinessResponse(BaseModel):
    """Readiness check response payload."""

    status: str
    checks: dict[str, str]


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Return application liveness status."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )


@router.get("/ready", response_model=ReadinessResponse)
async def readiness() -> ReadinessResponse:
    """Return application readiness status with dependency checks."""
    checks: dict[str, str] = {"api": "ok"}
    overall = "ok"

    # Future: add Redis, Qdrant, Langfuse connectivity checks here.

    return ReadinessResponse(status=overall, checks=checks)
