FROM python:3.11-slim AS builder

WORKDIR /app

RUN pip install uv==0.4.18

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev

FROM python:3.11-slim AS runtime

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY apps/ ./apps/
COPY packages/ ./packages/
COPY prompts/ ./prompts/

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"
ENV PYTHONUNBUFFERED=1

RUN useradd -u 1000 -m appuser && chown -R appuser /app
USER 1000

CMD ["python", "-m", "apps.worker"]
