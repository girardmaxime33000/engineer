# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- M0 Foundation: project structure, pyproject.toml, CI/CD workflows
- Centralized configuration via pydantic-settings (`packages/core/config.py`)
- Structured JSON logging via structlog (`packages/core/logging.py`)
- Domain models and exceptions (`packages/core/models.py`, `packages/core/exceptions.py`)
- FastAPI application skeleton with health and chat endpoints
- Docker Compose dev environment (Qdrant, Redis, Langfuse, Chroma)
- Makefile with `install`, `dev`, `test`, `eval`, `lint`, `typecheck`, `check`, `build` targets
- GitHub Actions CI: lint, typecheck, test, RAGAS eval, security scan
- GitHub Actions deploy: staging auto-deploy, production manual approval
- Pre-commit hooks: ruff, mypy, conventional commits, secret detection
- `.env.example` documenting all required environment variables
- PR template with eval results checklist
