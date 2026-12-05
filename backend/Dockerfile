# Contexto de build: a raiz do repositório (o código lê datasets/ a partir de /app).
# Build: docker compose build api

# --- dependências: venv criado a partir do lock, sem o projeto ---
FROM python:3.12-slim AS deps
COPY --from=ghcr.io/astral-sh/uv:0.12.12 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/backend/.venv
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

# --- imagem final: só o venv, o código e os dados curados ---
FROM python:3.12-slim AS run
ENV PATH=/app/backend/.venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/home/app
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --create-home --home-dir /home/app app

WORKDIR /app/backend
COPY --from=deps /app/backend/.venv /app/backend/.venv
COPY backend/app ./app
# GTFS (datasets/raw) NÃO entra na imagem: é montado como volume somente leitura no compose.
COPY datasets/curado /app/datasets/curado
COPY datasets/tarifas.json /app/datasets/tarifas.json

USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
