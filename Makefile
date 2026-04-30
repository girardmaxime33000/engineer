.PHONY: install dev test eval lint typecheck check build clean

# ── Variables ─────────────────────────────────────────────────────────────────
PYTHON      := python
UV          := uv
RUFF        := ruff
MYPY        := mypy
PYTEST      := pytest
DOCKER      := docker
COMPOSE     := docker compose
HELM        := helm

# ── Setup ─────────────────────────────────────────────────────────────────────
install:  ## Install all dependencies and configure pre-commit
	$(UV) sync
	$(UV) run pre-commit install

# ── Development ───────────────────────────────────────────────────────────────
dev:  ## Start all dev services (docker compose) with hot-reload
	$(COMPOSE) up -d
	$(UV) run uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

dev-services:  ## Start only docker compose services (no API)
	$(COMPOSE) up -d

dev-down:  ## Stop all dev services
	$(COMPOSE) down

# ── Tests ─────────────────────────────────────────────────────────────────────
test:  ## Run unit + integration tests with coverage
	$(UV) run $(PYTEST) tests/unit tests/integration -v

test-unit:  ## Run only unit tests
	$(UV) run $(PYTEST) tests/unit -v

test-integration:  ## Run only integration tests
	$(UV) run $(PYTEST) tests/integration -v

# ── Eval ──────────────────────────────────────────────────────────────────────
eval:  ## Run RAGAS evaluation pipeline on golden dataset
	$(UV) run python -m apps.eval.run --dataset datasets/golden_v1.jsonl --output reports/eval_latest.json

# ── Lint & Format ─────────────────────────────────────────────────────────────
lint:  ## Run ruff linter and formatter check
	$(UV) run $(RUFF) check .
	$(UV) run $(RUFF) format --check .

lint-fix:  ## Auto-fix ruff lint violations and format
	$(UV) run $(RUFF) check --fix .
	$(UV) run $(RUFF) format .

# ── Type checking ─────────────────────────────────────────────────────────────
typecheck:  ## Run mypy strict type checking
	$(UV) run $(MYPY) --strict packages/ apps/

# ── All checks ────────────────────────────────────────────────────────────────
check: lint typecheck test  ## Run lint + typecheck + tests (CI gate)

# ── Build ─────────────────────────────────────────────────────────────────────
build:  ## Build all Docker images
	$(DOCKER) build -f infra/docker/api.Dockerfile -t ai-platform/api:latest .
	$(DOCKER) build -f infra/docker/worker.Dockerfile -t ai-platform/worker:latest .

# ── Deploy ────────────────────────────────────────────────────────────────────
deploy-staging:  ## Deploy to staging via Helm
	$(HELM) upgrade --install ai-platform-staging infra/helm/ai-platform \
		--namespace staging --create-namespace \
		-f infra/helm/ai-platform/values.staging.yaml

deploy-prod:  ## Deploy to production via Helm (requires manual approval in CI)
	$(HELM) upgrade --install ai-platform infra/helm/ai-platform \
		--namespace production --create-namespace \
		-f infra/helm/ai-platform/values.prod.yaml

# ── Cleanup ───────────────────────────────────────────────────────────────────
clean:  ## Remove build artifacts and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
	rm -rf reports/coverage reports/*.json

# ── Help ──────────────────────────────────────────────────────────────────────
help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
