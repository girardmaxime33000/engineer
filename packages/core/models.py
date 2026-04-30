"""Shared domain models used across platform packages."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Complexity(StrEnum):
    """Query complexity level for LLM routing."""

    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"


class TaskType(StrEnum):
    """Task type for LLM model selection."""

    RAG = "rag"
    AGENT = "agent"
    CLASSIFICATION = "classification"
    EMBEDDING = "embedding"


class Document(BaseModel):
    """A raw document before chunking."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    source: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    doc_type: str = "text"


class Chunk(BaseModel):
    """A document chunk ready for embedding and indexing."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    embedding: list[float] | None = None
    token_count: int | None = None
    chunk_index: int = 0


class SearchResult(BaseModel):
    """A single vector store search result."""

    chunk: Chunk
    score: float
    rerank_score: float | None = None


class ChatMessage(BaseModel):
    """A single message in a conversation."""

    role: str  # "user" | "assistant" | "system"
    content: str


class UsageStats(BaseModel):
    """LLM token usage and cost for a single request."""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    model: str = ""
    latency_ms: int = 0
