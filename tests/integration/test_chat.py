"""Integration tests for the chat endpoint."""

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
async def test_chat_returns_200(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Hello, what can you do?"},
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_chat_response_schema(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Hello"},
    )
    data = response.json()
    assert "answer" in data
    assert "model_used" in data
    assert "sources" in data
    assert "latency_ms" in data
    assert isinstance(data["sources"], list)
    assert isinstance(data["latency_ms"], int)


@pytest.mark.anyio
async def test_chat_empty_message_returns_422(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/chat",
        json={"message": ""},
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_chat_with_session_id(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Hello", "session_id": "sess-123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "sess-123"


@pytest.mark.anyio
async def test_chat_force_model_via_header(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Hello"},
        headers={"X-Force-Model": "gpt-4o"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["model_used"] == "gpt-4o"


@pytest.mark.anyio
async def test_chat_force_model_via_body(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Hello", "force_model": "claude-sonnet-4"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["model_used"] == "claude-sonnet-4"
