# AIOdds Multi-stage Docker Build
# Stage 1: Builder - Install dependencies and build Python virtual environment
# Phase 7.3: Container Registry Configuration
FROM python:3.12-slim AS builder

# Build metadata labels
ARG BUILD_VERSION="v0.1.0"
ARG BUILD_DATE=""
ARG GITHUB_REPOSITORY_URL=""
ARG GITHUB_SHA=""
ARG GITHUB_REPOSITORY=""

# Set build environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Setup virtual environment
RUN python -m venv /opt/venv

# Install dependencies first for better layer caching
COPY backend/requirements.txt /tmp/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /tmp/requirements.txt

# Stage 2: Runtime - Production minimal image with app code
FROM python:3.12-slim AS runtime

# Build args for OCI labels
ARG GITHUB_REPOSITORY_URL=""
ARG GITHUB_SHA=""
ARG GITHUB_REPOSITORY=""

# OCI Image Labels for container registry
LABEL org.opencontainers.image.source=${GITHUB_REPOSITORY_URL}
LABEL org.opencontainers.image.version=${GITHUB_SHA}
LABEL org.opencontainers.image.title="AIOdds Backend"
LABEL org.opencontainers.image.description="AIOdds sports prediction API backend with model serving"
LABEL org.opencontainers.image.authors="Claude Code"
LABEL org.opencontainers.image.licenses=MIT
LABEL org.opencontainers.image.platforms=linux/amd64,linux/arm64

# Set production environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app"

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Copy application code structure
COPY backend/app ./app
COPY backend/app/sports ./app/sports
COPY backend/app/core ./app/core
COPY backend/app/providers ./app/providers

# Copy model artifacts from GHCR
# Models are extracted during CI build and pushed to artifacts/
# Runtime loads models from GHCR at startup

# Add healthcheck endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000

# Default command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Stage 3: Model Serving - Optimized image with pre-loaded models
FROM runtime AS model-serving

# Sport-specific model tags for registry
# basketball-baseline-logistic-v1
# cricket-baseline-logistic-v1
# volleyball-baseline-logistic-v1

# Environment variables for model loading
ENV MODEL_REGISTRY_PATH="/app/orchestration/model_registry.json"
ENV MODEL_ARTIFACTS_PATH="/app/artifacts/models"

# Stage 4: Development - Full development environment
FROM builder AS dev

# Install dev dependencies
RUN pip install pytest black flake8 mypy

WORKDIR /app
# Mount source code during development
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]