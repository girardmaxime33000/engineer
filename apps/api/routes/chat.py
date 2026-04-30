"""Chat endpoint — M1 stub, will gain RAG in M2."""

from __future__ import annotations

import time
from typing import Any

import structlog
from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel, Field

logger = structlog.get_logger(__name__)
router = APIRouter()


class ChatRequest(BaseModel):
    """Incoming chat request payload."""

    message: str = Field(..., min_length=1, max_length=4096)
    session_id: str | None = None
    user_id: str | None = None
    stream: bool = False
    force_model: str | None = None


class SourceReference(BaseModel):
    """A document source cited in the response."""

    document_id: str
    chunk_id: str
    source: str
    score: float


class ChatResponse(BaseModel):
    """Chat response payload."""

    answer: str
    session_id: str | None
    model_used: str
    sources: list[SourceReference] = Field(default_factory=list)
    usage: dict[str, Any] = Field(default_factory=dict)
    latency_ms: int


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat(
    request: ChatRequest,
    x_force_model: str | None = Header(default=None, alias="X-Force-Model"),
) -> ChatResponse:
    """Process a chat request.

    Stub implementation for M0/M1 — LLM integration added in M1,
    RAG context added in M2.
    """
    start = time.monotonic()

    # X-Force-Model header overrides model routing
    force_model = x_force_model or request.force_model

    await logger.ainfo(
        "chat_request_received",
        session_id=request.session_id,
        user_id=request.user_id,
        force_model=force_model,
        message_length=len(request.message),
    )

    # Placeholder: will be replaced by LLM + RAG pipeline in M1/M2
    if not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Message cannot be empty.",
        )

    latency_ms = int((time.monotonic() - start) * 1000)

    return ChatResponse(
        answer="[M0 stub] LLM integration coming in M1.",
        session_id=request.session_id,
        model_used=force_model or "stub",
        sources=[],
        usage={},
        latency_ms=latency_ms,
    )
