"""Centralized application configuration via pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file.

    All secrets must be provided via environment; never hardcode values here.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ── LLM providers ────────────────────────────────────────────────────────
    openai_api_key: str
    anthropic_api_key: str
    cohere_api_key: str | None = None
    mistral_api_key: str | None = None
    google_api_key: str | None = None

    # ── Vector DB ─────────────────────────────────────────────────────────────
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection_name: str = "ai_platform"

    # ── Observability ─────────────────────────────────────────────────────────
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_host: str = "http://localhost:3000"

    # ── Cache ─────────────────────────────────────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"
    semantic_cache_threshold: float = 0.95
    semantic_cache_ttl_seconds: int = 3600

    # ── Application ───────────────────────────────────────────────────────────
    environment: str = "development"
    log_level: str = "INFO"
    app_name: str = "ai-platform"
    app_version: str = "0.1.0"

    # ── LLM routing defaults ──────────────────────────────────────────────────
    llm_primary_complex: str = "claude-opus-4"
    llm_primary_standard: str = "claude-sonnet-4"
    llm_primary_simple: str = "claude-haiku-4"
    llm_fallback_complex: str = "gpt-4o"
    llm_fallback_standard: str = "gpt-4o-mini"
    llm_fallback_simple: str = "mistral-small"
    llm_embedding_model: str = "text-embedding-3-large"
    llm_reranker_model: str = "rerank-english-v3.0"

    # ── RAG ───────────────────────────────────────────────────────────────────
    rag_retrieval_top_k: int = 10
    rag_rerank_top_k: int = 5
    rag_use_reranker: bool = True
    rag_use_hyde: bool = False
    rag_hybrid_alpha: float = 0.5

    # ── API ───────────────────────────────────────────────────────────────────
    api_rate_limit_per_minute: int = 60
    api_max_request_tokens: int = 4096

    # ── Worker ────────────────────────────────────────────────────────────────
    worker_concurrency: int = 4
    ingestion_batch_size: int = 100

    @property
    def is_production(self) -> bool:
        """Return True when running in production environment."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Return True when running in development environment."""
        return self.environment == "development"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings singleton."""
    return Settings()
