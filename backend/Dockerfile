# Stage 1: Builder
FROM python:3.12-slim AS builder

# Set build environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Install build dependencies
# Include rust/cargo for scikit-learn/other compiled dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Setup virtual environment
RUN python -m venv /opt/venv

# Install dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime Base
FROM python:3.12-slim AS runtime

# Set production environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app"

# Install runtime dependencies (only what is needed for execution)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy virtual environment and application code
COPY --from=builder /opt/venv /opt/venv
COPY backend/app ./app
COPY backend/app/sports ./app/sports

# Copy model artifacts (extracted by model-extraction job)
COPY backend/app/sports/basketball/models ./app/sports/basketball/models
COPY backend/app/sports/cricket/models ./app/sports/cricket/models
COPY backend/app/sports/volleyball/models ./app/sports/volleyball/models

# Add healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000

# Default command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Stage 3: Model Serving Optimization
FROM runtime AS model-serving

# Model artifacts are already copied in runtime stage

# Optimization: Pre-warm/load models if necessary during build
# ENV MODEL_PATH=/app/sports

# Stage 4: Development
FROM builder AS dev

# Install dev dependencies
RUN pip install pytest black flake8

WORKDIR /app
# Mount source code during development
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]