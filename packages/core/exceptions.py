"""Domain exceptions for the AI platform."""


class AIPlatformError(Exception):
    """Base exception for all platform errors."""


class ConfigurationError(AIPlatformError):
    """Raised when required configuration is missing or invalid."""


class LLMError(AIPlatformError):
    """Raised when an LLM call fails after retries."""


class LLMRateLimitError(LLMError):
    """Raised when LLM provider rate limit is exceeded."""


class EmbeddingError(AIPlatformError):
    """Raised when embedding generation fails."""


class VectorStoreError(AIPlatformError):
    """Raised when a vector store operation fails."""


class IngestionError(AIPlatformError):
    """Raised when document ingestion fails."""


class RetrievalError(AIPlatformError):
    """Raised when retrieval pipeline fails."""


class CacheError(AIPlatformError):
    """Raised when cache read/write fails."""


class GuardrailError(AIPlatformError):
    """Raised when a guardrail check blocks a request."""


class AgentError(AIPlatformError):
    """Raised when the agent graph encounters an unrecoverable error."""


class PromptNotFoundError(AIPlatformError):
    """Raised when a requested prompt is not in the registry."""
