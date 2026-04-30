"""Unit tests for centralized configuration."""

import os
from unittest.mock import patch

import pytest

from packages.core.config import Settings, get_settings

MINIMAL_ENV = {
    "OPENAI_API_KEY": "sk-test-openai",
    "ANTHROPIC_API_KEY": "sk-ant-test",
    "LANGFUSE_PUBLIC_KEY": "pk-lf-test",
    "LANGFUSE_SECRET_KEY": "sk-lf-test",
    "ENVIRONMENT": "development",
    "LOG_LEVEL": "INFO",
}


def _make_settings(**overrides: str) -> Settings:
    env = {**MINIMAL_ENV, **overrides}
    with patch.dict(os.environ, env, clear=False):
        return Settings(_env_file=None)  # type: ignore[call-arg]


class TestSettings:
    def test_required_keys_present(self) -> None:
        settings = _make_settings()
        assert settings.openai_api_key == "sk-test-openai"
        assert settings.anthropic_api_key == "sk-ant-test"
        assert settings.langfuse_public_key == "pk-lf-test"
        assert settings.langfuse_secret_key == "sk-lf-test"

    def test_defaults_applied(self) -> None:
        settings = _make_settings()
        assert settings.environment == "development"
        assert settings.log_level == "INFO"
        assert settings.qdrant_url == "http://localhost:6333"
        assert settings.redis_url == "redis://localhost:6379/0"
        assert settings.langfuse_host == "http://localhost:3000"

    def test_is_production_false_by_default(self) -> None:
        settings = _make_settings()
        assert settings.is_production is False
        assert settings.is_development is True

    def test_is_production_true_when_env_set(self) -> None:
        settings = _make_settings(ENVIRONMENT="production")
        assert settings.is_production is True
        assert settings.is_development is False

    def test_optional_keys_default_to_none(self) -> None:
        settings = _make_settings()
        assert settings.cohere_api_key is None
        assert settings.qdrant_api_key is None

    def test_rag_defaults(self) -> None:
        settings = _make_settings()
        assert settings.rag_retrieval_top_k == 10
        assert settings.rag_rerank_top_k == 5
        assert settings.rag_use_reranker is True
        assert settings.rag_use_hyde is False

    def test_semantic_cache_threshold(self) -> None:
        settings = _make_settings(SEMANTIC_CACHE_THRESHOLD="0.90")
        assert settings.semantic_cache_threshold == pytest.approx(0.90)


class TestGetSettings:
    def test_returns_settings_instance(self) -> None:
        with patch.dict(os.environ, MINIMAL_ENV):
            get_settings.cache_clear()  # type: ignore[attr-defined]
            settings = get_settings()
            assert isinstance(settings, Settings)

    def test_singleton_cached(self) -> None:
        with patch.dict(os.environ, MINIMAL_ENV):
            get_settings.cache_clear()  # type: ignore[attr-defined]
            s1 = get_settings()
            s2 = get_settings()
            assert s1 is s2
