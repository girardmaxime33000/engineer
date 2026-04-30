"""Unit tests for domain exceptions hierarchy."""

import pytest

from packages.core.exceptions import (
    AgentError,
    AIPlatformError,
    CacheError,
    ConfigurationError,
    EmbeddingError,
    GuardrailError,
    IngestionError,
    LLMError,
    LLMRateLimitError,
    PromptNotFoundError,
    RetrievalError,
    VectorStoreError,
)


class TestExceptionHierarchy:
    def test_all_inherit_from_base(self) -> None:
        exceptions = [
            ConfigurationError,
            LLMError,
            LLMRateLimitError,
            EmbeddingError,
            VectorStoreError,
            IngestionError,
            RetrievalError,
            CacheError,
            GuardrailError,
            AgentError,
            PromptNotFoundError,
        ]
        for exc_class in exceptions:
            assert issubclass(exc_class, AIPlatformError)

    def test_llm_rate_limit_inherits_llm_error(self) -> None:
        assert issubclass(LLMRateLimitError, LLMError)

    def test_can_raise_and_catch_base(self) -> None:
        with pytest.raises(AIPlatformError):
            raise ConfigurationError("missing key")

    def test_message_preserved(self) -> None:
        try:
            raise LLMError("provider down")
        except LLMError as exc:
            assert str(exc) == "provider down"
