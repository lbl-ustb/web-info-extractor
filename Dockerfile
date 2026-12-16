# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONDONTWRITEBYTECODE=1

# Install exact runtime and development dependencies from the lock file.
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
COPY tests ./tests
RUN uv sync --locked --all-extras --dev

# Run the complete offline test suite by default when the container starts.
CMD ["uv", "run", "--no-sync", "pytest", "-q"]
