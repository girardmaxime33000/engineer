"""Integration tests for health and readiness endpoints."""

import os
from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

MINIMAL_ENV = {
    "OPENAI_API_KEY": "sk-test",
    "ANTHROPIC_API_KEY": "sk-ant-test",
    "LANGFUSE_PUBLIC_KEY": "pk-lf-test",
    "LANGFUSE_SECRET_KEY": "sk-lf-test",
    "ENVIRONMENT": "test",
}


@pytest.fixture()
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture()
async def client() -> AsyncClient:  # type: ignore[misc]
    with patch.dict(os.environ, MINIMAL_ENV):
        from packages.core.config import get_settings

        get_settings.cache_clear()  # type: ignore[attr-defined]

        from apps.api.main import create_app

        app = create_app()
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac


@pytest.mark.anyio
async def test_health_returns_200(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_health_response_schema(client: AsyncClient) -> None:
    response = await client.get("/health")
    data = response.json()
    assert data["status"] == "ok"
    assert "app" in data
    assert "version" in data
    assert "environment" in data


@pytest.mark.anyio
async def test_readiness_returns_200(client: AsyncClient) -> None:
    response = await client.get("/ready")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_readiness_response_schema(client: AsyncClient) -> None:
    response = await client.get("/ready")
    data = response.json()
    assert data["status"] == "ok"
    assert "checks" in data
    assert data["checks"]["api"] == "ok"
