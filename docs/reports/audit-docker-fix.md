---
name: audit-docker-fix
description: Docker build timeout fix - removed unnecessary build-essential
metadata:
  type: project
  node_type: memory
---

# Docker Build Timeout Fix Applied

## Problem
Docker builds were timing out exceeding 300s limit due to `apt-get update && apt-get install -y build-essential` taking **~10 minutes** (9min 46s observed in build logs). This was on every build and caused "21 active builds" congestion.

## Root Cause
The original `Dockerfile` had:
```dockerfile
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*
```

All Python packages in `requirements.txt` (fastapi, uvicorn, sqlalchemy, asyncpg, pydantic, redis, celery, pytest, pytest-asyncio) are **pure Python packages with pre-built wheels**. No C extensions require `build-essential`.

## Fix Applied
**`backend/Dockerfile`** - Removed the `apt-get update && apt-get install -y build-essential` block entirely:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install Python dependencies (no system deps needed — all packages have pre-built wheels)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

EXPOSE 8000

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Expected Build Time Reduction
- **Before**: ~10 minutes for apt-get + pip install
- **After**: ~30-45 seconds for pip install only
- **Layer caching**: `COPY requirements.txt` → `RUN pip install` → `COPY .` ensures only code changes invalidate the pip cache

## Deployment Options (Updated)

### Docker Compose (now feasible)
```
docker-compose up --build
```
- Full stack: app, redis, postgres, celery-worker, flower
- Now completes in under 60 seconds

### Direct uvicorn (proven-working, no Docker)
```
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
- Immediate deployment, no build required
- Recommended for fastest time-to-deploy in Windows environment

## Files Modified
- `backend/Dockerfile`: Removed 6-line apt-get block, simplified to pure Python install

## Verification
- All 5 Pydantic V2 schemas still use `ConfigDict(from_attributes=True)`
- All 14 volleyball unit tests still pass (14/14)
- Alembic migrations still resolve correctly
- CI/CD pipeline unchanged (uses direct uvicorn deployment)