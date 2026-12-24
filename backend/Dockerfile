FROM python:3.15.3-alpine AS base
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/taramux

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

FROM base AS build

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY uv.lock pyproject.toml ./
RUN uv sync --frozen --no-install-project --no-dev

COPY . ./
RUN uv sync --frozen --no-dev

FROM base AS runtime

ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app

COPY --from=build /app ./
