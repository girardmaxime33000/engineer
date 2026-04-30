# CLAUDE.md — AI Platform

## Project context

This is a modular AI platform for deploying business assistants (support, sales, ops) using RAG and multi-agent architectures. Read `SPEC.md` for the full technical specification before implementing any task.

## Development workflow (mandatory)

1. **Read** `SPEC.md` (the relevant milestone section) + this file before starting any task
2. **Read** all files in the affected module before editing
3. **Write tests first** (TDD) — tests go in `tests/unit/` or `tests/integration/`
4. **Implement** the feature
5. **Run** `make check` — fix all errors before committing
6. **Run** `make eval` if touching RAG or agents modules — verify thresholds
7. **Commit** using Conventional Commits format, then open a PR

## Stack & constraints

- Python 3.11+, uv (no requirements.txt — pyproject.toml only)
- FastAPI + Pydantic v2 (strict validation)
- LangGraph for agent orchestration
- LiteLLM for all LLM calls (never call a model directly)
- Qdrant (prod) / Chroma (dev) for vector storage
- structlog for all logging (no `print()` — caught by ruff T20)
- Prompts in `prompts/*.yaml` (no hardcoded strings in Python)
- Secrets via `pydantic-settings` + `.env` (never commit secrets)
- Semantic chunking only (no fixed-size chunks)

## Code conventions

- Type hints everywhere (mypy strict)
- Google-style docstrings
- Async-first for all I/O
- Max 50 lines per function, 500 lines per file
- PascalCase classes, snake_case functions/variables, UPPER_SNAKE_CASE constants
- Private: `_leading_underscore`

## Key file locations

| What | Where |
|---|---|
| App config | `packages/core/config.py` |
| Logging setup | `packages/core/logging.py` |
| Domain models | `packages/core/models.py` |
| Domain exceptions | `packages/core/exceptions.py` |
| FastAPI app | `apps/api/main.py` |
| Chat endpoint | `apps/api/routes/chat.py` |
| Health endpoint | `apps/api/routes/health.py` |
| Prompts | `prompts/<domain>/<name>.yaml` |
| Golden dataset | `datasets/golden_v1.jsonl` |

## Test mocking

- Mock LLM calls with `langchain.llms.fake.FakeListLLM` or VCR.py cassettes
- Never call real LLMs in unit tests
- Integration tests may call real services but need local docker compose running

## CI gates (all must pass for PR merge)

- `ruff check .` → 0 violations
- `mypy --strict packages/ apps/` → 0 errors
- `pytest` → coverage ≥ 80%
- RAGAS faithfulness ≥ 0.85 (PR to main only)
- RAGAS context recall ≥ 0.80 (PR to main only)

## LLM model selection

| Use case | Primary | Fallback |
|---|---|---|
| Complex reasoning | claude-opus-4 | gpt-4o |
| RAG generation | claude-sonnet-4 | gpt-4o-mini |
| Classification/routing | claude-haiku-4 | mistral-small |
| Embeddings | text-embedding-3-large | BGE-M3 (local) |
| Reranking | rerank-english-v3.0 | BGE-reranker-v2 |
