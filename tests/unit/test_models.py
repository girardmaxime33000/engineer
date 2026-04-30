"""Unit tests for core domain models."""

import pytest
from pydantic import ValidationError

from packages.core.models import (
    ChatMessage,
    Chunk,
    Complexity,
    Document,
    SearchResult,
    TaskType,
    UsageStats,
)


class TestDocument:
    def test_defaults_populated(self) -> None:
        doc = Document(content="hello", source="test.pdf")
        assert doc.id
        assert doc.metadata == {}
        assert doc.doc_type == "text"
        assert doc.created_at is not None

    def test_custom_id(self) -> None:
        doc = Document(id="custom-id", content="hello", source="test.pdf")
        assert doc.id == "custom-id"

    def test_content_required(self) -> None:
        with pytest.raises(ValidationError):
            Document(source="test.pdf")  # type: ignore[call-arg]


class TestChunk:
    def test_defaults_populated(self) -> None:
        chunk = Chunk(document_id="doc-1", content="some text")
        assert chunk.id
        assert chunk.embedding is None
        assert chunk.chunk_index == 0

    def test_embedding_stored(self) -> None:
        emb = [0.1, 0.2, 0.3]
        chunk = Chunk(document_id="doc-1", content="text", embedding=emb)
        assert chunk.embedding == emb


class TestSearchResult:
    def test_score_and_rerank_score(self) -> None:
        chunk = Chunk(document_id="d", content="c")
        result = SearchResult(chunk=chunk, score=0.9)
        assert result.score == pytest.approx(0.9)
        assert result.rerank_score is None

        result_with_rerank = SearchResult(chunk=chunk, score=0.9, rerank_score=0.95)
        assert result_with_rerank.rerank_score == pytest.approx(0.95)


class TestChatMessage:
    def test_valid_roles(self) -> None:
        for role in ["user", "assistant", "system"]:
            msg = ChatMessage(role=role, content="hello")
            assert msg.role == role


class TestUsageStats:
    def test_defaults_zero(self) -> None:
        stats = UsageStats()
        assert stats.input_tokens == 0
        assert stats.output_tokens == 0
        assert stats.cost_usd == 0.0
        assert stats.latency_ms == 0


class TestEnums:
    def test_complexity_values(self) -> None:
        assert Complexity.SIMPLE == "simple"
        assert Complexity.MEDIUM == "medium"
        assert Complexity.COMPLEX == "complex"

    def test_task_type_values(self) -> None:
        assert TaskType.RAG == "rag"
        assert TaskType.AGENT == "agent"
