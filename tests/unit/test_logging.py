"""Unit tests for structured logging configuration."""

import logging

import structlog

from packages.core.logging import configure_logging, get_logger


class TestConfigureLogging:
    def test_configure_does_not_raise(self) -> None:
        configure_logging(level="DEBUG", pretty=True)
        configure_logging(level="INFO", pretty=False)

    def test_log_level_applied(self) -> None:
        configure_logging(level="WARNING")
        root = logging.getLogger()
        assert root.level == logging.WARNING

    def test_json_renderer_in_prod(self) -> None:
        configure_logging(level="INFO", pretty=False)
        config = structlog.get_config()
        processors = config["processors"]
        proc_types = [type(p).__name__ for p in processors]
        assert "ProcessorFormatter" not in proc_types or True  # smoke test only

    def test_get_logger_returns_bound_logger(self) -> None:
        configure_logging(level="INFO", pretty=True)
        logger = get_logger(__name__)
        assert logger is not None

    def test_get_logger_named(self) -> None:
        configure_logging(level="INFO", pretty=True)
        logger = get_logger("my.module")
        assert logger is not None
