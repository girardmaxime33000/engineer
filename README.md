# AI Platform

Modular AI platform for deploying business assistants (support, sales, ops) based on RAG and multi-agent architectures.

## Quickstart (5 minutes)

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker & Docker Compose

### 1. Clone & install dependencies

```bash
git clone <repo-url> && cd ai-platform
uv sync
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys (OpenAI, Anthropic, Langfuse)
```

### 3. Start dev services

```bash
make dev-services
# Starts: Qdrant, Redis, Langfuse, Chroma
```

Visit Langfuse at http://localhost:3000 to create your first project and get API keys.

### 4. Start the API

```bash
make dev
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 5. Test the API

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'
```

## Development commands

| Command | Description |
|---|---|
| `make install` | Install dependencies + pre-commit hooks |
| `make dev` | Start dev services + API with hot-reload |
| `make test` | Run tests with coverage |
| `make eval` | Run RAGAS eval on golden dataset |
| `make lint` | Ruff check + format check |
| `make typecheck` | mypy --strict |
| `make check` | lint + typecheck + test (CI gate) |
| `make build` | Build Docker images |

## Architecture

```
apps/
├── api/          # FastAPI gateway
├── worker/       # Async task processing
└── eval/         # Eval CLI pipeline

packages/
├── core/         # Domain models, config, logging, exceptions
├── rag/          # Ingestion, retrieval, reranking
├── agents/       # LangGraph orchestration
├── llm/          # LiteLLM wrapper, prompt registry, semantic cache
├── observability/# Langfuse client, tracing, metrics
└── evaluation/   # RAGAS + DeepEval wrappers

infra/
├── docker/       # Dockerfiles
├── helm/         # Kubernetes charts
└── terraform/    # IaC (optional)

prompts/          # Versioned prompt YAML files
datasets/         # Golden eval datasets (.jsonl)
```

## Milestones

| Milestone | Status | Description |
|---|---|---|
| M0 — Foundation | ✅ | Repo, CI, dev environment |
| M1 — LLM Layer | 🚧 | LiteLLM, prompt registry, routing |
| M2 — RAG v1 | ⏳ | Ingestion, hybrid retrieval, reranking |
| M3 — Observability | ⏳ | Langfuse, RAGAS eval pipeline |
| M4 — Agents | ⏳ | LangGraph multi-step agents |
| M5 — Cache | ⏳ | Semantic cache, batch embeddings |
| M6 — Guardrails | ⏳ | PII, output validation, rate limiting |
| M7 — K8s | ⏳ | Helm, KEDA autoscaling, CI/CD |
| M8 — Production | ⏳ | Load tests, runbook, final polish |

## KPIs (CI gates)

| Metric | Threshold | Measured by |
|---|---|---|
| Unit test coverage | ≥ 80% | pytest-cov |
| Faithfulness (RAGAS) | ≥ 0.85 | eval pipeline |
| Context recall (RAGAS) | ≥ 0.80 | eval pipeline |
| Latency p95 /chat | ≤ 5s | k6 |
| Avg cost / request | ≤ €0.05 | Langfuse |
| mypy errors | 0 | mypy --strict |
| Ruff violations | 0 | ruff check |

## Contributing

See [SPEC.md](SPEC.md) for full technical specification and development workflow.
