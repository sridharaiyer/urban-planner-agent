FROM python:3.12-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency definition first (layer caching)
COPY pyproject.toml ./

# Install dependencies
RUN uv sync --no-dev

# Copy application code and data
COPY backend/ ./backend/
COPY data/ ./data/

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
