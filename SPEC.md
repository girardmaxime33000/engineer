# SPEC.md — AI Platform Technical Specification

> This document is the source of truth for the AI platform. Read the relevant section before implementing any task.

## Mission

Build a modular AI platform to deploy business assistants (support, sales, ops) based on RAG and multi-agent architectures. The platform must be:

- **Measurable**: every response traceable, scored, auditable
- **Industrializable**: from POC to prod in under 2 weeks
- **Multi-provider**: no critical dependency on a single LLM
- **Cost-aware**: cost/request monitoring, semantic cache, intelligent routing

## Stack

| Layer | Technology | Min Version |
|---|---|---|
| Language | Python | 3.11+ |
| Package manager | uv | latest |
| API framework | FastAPI | 0.110+ |
| Validation | Pydantic | v2 |
| Agent orchestration | LangGraph | 0.2+ |
| LLM abstraction | LiteLLM | latest |
| Vector DB (prod) | Qdrant | 1.10+ |
| Vector DB (dev) | Chroma | latest |
| Embeddings (default) | OpenAI text-embedding-3-large | — |
| Embeddings (fallback) | BGE-M3 (HuggingFace) | — |
| Reranker | Cohere Rerank v3 or BGE-reranker-v2 | — |
| Observability | Langfuse (self-hosted) | 2.0+ |
| Eval | RAGAS + DeepEval | latest |
| Cache | Redis (semantic via embeddings) | 7+ |
| Container | Docker + docker-compose | — |
| Orchestration | Kubernetes + Helm | 1.28+ |
| Autoscaling | KEDA | latest |
| CI/CD | GitHub Actions | — |
| Tests | pytest + pytest-asyncio | — |
| Lint/format | ruff | latest |
| Type checking | mypy (strict) | latest |

## Strict prohibitions

- No `requirements.txt` → `pyproject.toml` only
- No `print()` → structured logging (structlog)
- No hardcoded prompts in code → versioned `.yaml` files
- No plaintext API keys → environment variables + Pydantic Settings
- No direct LLM model calls → always via LiteLLM proxy
- No fixed-size chunking → semantic chunking only

## Architecture

```
apps/
├── api/                    # FastAPI gateway
├── worker/                 # Async tasks (Celery or ARQ)
└── eval/                   # CLI eval pipeline

packages/
├── core/                   # Domain models, interfaces, shared
├── rag/                    # RAG pipeline (ingestion, retrieval, reranking)
├── agents/                 # LangGraph orchestration (planner/executor/critic)
├── llm/                    # LiteLLM wrapper, prompt registry, semantic cache
├── observability/          # Langfuse client, tracing, metrics
└── evaluation/             # RAGAS + DeepEval wrappers, golden datasets

infra/
├── docker/                 # Dockerfiles
├── helm/                   # Kubernetes Charts
└── terraform/              # IaC (optional)

prompts/                    # Versioned prompts (.yaml)
datasets/                   # Golden eval datasets (.jsonl)
```

## KPIs & CI blocking thresholds

| Metric | Min threshold | Measured by |
|---|---|---|
| Unit test coverage | 80% | pytest-cov |
| Faithfulness (RAGAS) | 0.85 | eval pipeline |
| Context recall (RAGAS) | 0.80 | eval pipeline |
| Latency p95 /chat | 5s | k6 or locust |
| Avg cost / request | €0.05 | Langfuse |
| mypy errors | 0 | mypy --strict |
| Ruff violations | 0 | ruff check |

## Authorized LLM models (via LiteLLM)

| Use case | Primary model | Fallback |
|---|---|---|
| Complex reasoning | claude-opus-4 | gpt-4o |
| RAG generation | claude-sonnet-4 | gpt-4o-mini |
| Classification/routing | claude-haiku-4 or gpt-4o-mini | mistral-small |
| Embeddings | text-embedding-3-large | BGE-M3 (local) |
| Reranking | rerank-v3 (Cohere) | BGE-reranker-v2 (local) |

Automatic routing via query complexity classifier → appropriate model.

---

## M0 — Foundation

### Task 0.1 — Repo initialization ✅
- pyproject.toml, directory structure, dev tooling
- Acceptance: `uv sync` works, `make check` passes, CI triggers on PR

### Task 0.2 — Centralized config ✅
- `packages/core/config.py` using pydantic-settings
- `.env.example` documenting all variables
- Singleton `get_settings()` with `@lru_cache`

### Task 0.3 — Docker Compose dev ✅
- Services: Qdrant, Redis, Langfuse (+ Postgres), Chroma
- Healthchecks, named volumes, `make dev` shortcut

### Task 0.4 — Structured logging ✅
- `packages/core/logging.py` via structlog
- JSON in prod, console-friendly in dev
- Trace ID via contextvars

---

## M1 — LLM Layer

### Task 1.1 — LiteLLM wrapper
- `packages/llm/client.py`: `LLMClient` with `complete()` and `stream()`
- Support: OpenAI, Anthropic, Mistral, Google
- Exponential retry on rate limits (3 attempts)
- Automatic fallback on provider down
- Cost via `litellm.completion_cost()`
- Unit tests with FakeListLLM

### Task 1.2 — Prompt registry
- `packages/llm/prompts.py`: `PromptRegistry` loading `.yaml` files
- Semantic versioning of prompts
- Pydantic schema validation of YAML
- Hot-reload in dev, cached in prod

### Task 1.3 — Complexity-based routing
- `packages/llm/router.py`: `ModelRouter`
- Classification < 500ms
- Override via `X-Force-Model` header

### Task 1.4 — Minimal /chat endpoint
- `apps/api/routes/chat.py`: direct LLM (no RAG yet)
- SSE streaming support
- Integration tests with httpx.AsyncClient
- Latency p95 < 3s on short prompt

---

## M2 — RAG Pipeline v1

### Task 2.1 — Ingestion pipeline
- `packages/rag/ingestion.py`: parse → chunk → embed → index
- Semantic chunker (LangChain SemanticChunker)
- Contextual retrieval: prefix each chunk with LLM-generated parent summary
- Support: PDF, DOCX, MD, HTML, TXT
- Idempotent: re-ingesting same file = no duplicates
- Batch embeddings: 100 chunks at a time

### Task 2.2 — Vector store abstraction
- `packages/rag/vector_store.py`: abstract `VectorStore` + `QdrantStore` + `ChromaStore`
- Hybrid search: dense + BM25
- Metadata filtering
- Migration script between stores

### Task 2.3 — Retrieval pipeline
- `packages/rag/retrieval.py`: `Retriever`
- Query expansion (optional HyDE or multi-query)
- Hybrid search: 50 candidates
- Reranker: Cohere rerank-v3 (prod) or BGE-reranker-v2 (local)
- Final top-5
- Latency p95 < 800ms

### Task 2.4 — /chat endpoint with RAG
- Retrieve context, format, generate with prompt registry
- Sources returned in response (citations)
- End-to-end latency p95 < 5s

---

## M3 — Observability & Eval

### Task 3.1 — Langfuse integration
- `packages/observability/langfuse_client.py`
- Every /chat request traced (trace + spans)
- Cost, tokens, prompt version in metadata
- Configurable sampling

### Task 3.2 — Golden dataset
- `datasets/golden_v1.jsonl`: min 50 Q/A pairs
- 60% factual, 30% analytical, 10% conversational
- JSONL schema validated by script

### Task 3.3 — RAGAS pipeline
- `packages/evaluation/ragas_eval.py`
- `make eval` runs full pipeline
- HTML report in `reports/`
- CI blocks PR if faithfulness < 0.85 or context_recall < 0.80

### Task 3.4 — Custom dashboard
- `docs/dashboards/grafana.json`
- Metrics: latency p50/p95/p99, cost/day, RAGAS rolling 7d, error rate

---

## M4 — Multi-step Agents

### Task 4.1 — Tool registry
- `packages/agents/tools.py`: search_knowledge_base, execute_sql, call_internal_api
- Strict Pydantic input schemas
- Tool whitelisting per agent
- Audit log in Langfuse, timeout 10s

### Task 4.2 — LangGraph graph
- `packages/agents/graph.py`: planner → executor → critic → synthesizer
- Max 3 critic→executor iterations
- Checkpointing via MemorySaver
- Intermediate step streaming (SSE)

### Task 4.3 — /agent endpoint
- `apps/api/routes/agent.py`
- SSE streaming of steps
- Latency p95 < 15s for 3-step workflow
- Cost < €0.20 per agent run

---

## M5 — Cache & Optimization

### Task 5.1 — Semantic cache
- `packages/llm/cache.py`: Redis vector index, threshold 0.95
- Per-endpoint configurable threshold
- Hit rate exposed as metric
- Pattern-based invalidation

### Task 5.2 — Batch embeddings
- Accumulate requests for 50ms or 100 items
- Throughput 10x vs individual requests

### Task 5.3 — Distillation routing
- Simple + short context → lightweight model
- -30% cost target, RAGAS delta < 2 points

---

## M6 — Guardrails & Security

### Task 6.1 — Input validation & PII
- `packages/core/guardrails.py` via Presidio
- Anonymize before LLM, re-inject after response
- Zero PII in Langfuse logs, overhead < 50ms

### Task 6.2 — Output guardrails
- Hallucination detection (quick faithfulness check)
- Inappropriate content filtering
- Format validation (JSON schema, regex)

### Task 6.3 — Rate limiting & auth
- API keys per tenant
- Rate limit via slowapi + Redis
- Monthly quota configurable

---

## M7 — K8s Industrialization

### Task 7.1 — Multi-stage Dockerfiles
- `infra/docker/api.Dockerfile`, `worker.Dockerfile`
- Image < 500MB, Trivy scan no critical CVE, non-root user

### Task 7.2 — Helm chart
- `infra/helm/ai-platform/`
- HPA + KEDA ScaledObject on queue depth
- External Secrets Operator for secrets
- `helm install --dry-run` validates

### Task 7.3 — Full CI/CD
- PR → staging in < 10min
- Prod rollback < 2min

---

## M8 — Production & Polish

### Task 8.1 — Incident runbook
- `docs/runbook.md`: LLM provider down, slow vector DB, cost spike, hallucination spike

### Task 8.2 — Load testing
- `tests/load/k6_chat.js`: 100 RPS sustained 10min + spike 0→500 RPS in 30s
- p95 < 5s at 100 RPS

### Task 8.3 — Final documentation
- README.md quickstart (5 min)
- docs/architecture.md (C4 diagrams)
- docs/api.md (endpoint reference)
- docs/eval.md (methodology + benchmarks)

### Task 8.4 — Prod smoke tests
- 20 E2E tests post-deploy: /health, /ready, /chat, /agent, latency, Langfuse feed
