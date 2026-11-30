FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000

WORKDIR /app

# Install uv for fast, reliable dependency installation
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency configuration
COPY mcp_server/pyproject.toml mcp_server/uv.lock* /app/mcp_server/

# Install dependencies into system environment
WORKDIR /app/mcp_server
RUN uv pip install --system -r pyproject.toml

# Copy repository content (including all skills categories)
WORKDIR /app
COPY . /app

EXPOSE 8000

# Start Uvicorn pointing to mcp_server.server:app
CMD ["sh", "-c", "uvicorn mcp_server.server:app --host 0.0.0.0 --port ${PORT}"]
