---
name: deployment-pipeline-architecture
description: AIOdds deployment pipeline architecture design for environment parity across platforms
metadata:
  type: project_memory
  node_type: memory
---

# AIOdds Deployment Pipeline Architecture

## Overview

This document defines the standardized deployment pipeline architecture for AIOdds, ensuring environment parity across Heroku, Railway, Fly.io, and self-hosted Docker deployments.

## Architecture Layers

### 1. Container Image Layer

**Base Images**:
- `python:3.12-slim` - Multi-stage optimized
- `postgres:15-alpine` - Lightweight database
- `redis:7-alpine` - Lightweight cache/broker

**Build Strategy**:
- Multi-stage Docker builds
- BuildKit enabled for caching
- Image: `ghcr.io/SimonMukui/aiodds/{backend|worker|frontend}`
- Tags: `sha-{shortsha}`, `branch-{name}`, `latest` (on main)

### 2. Service Layer

| Service | Image | Port | Health Check |
|---------|-------|------|--------------|
| app | backend:latest | 8000 | GET /health/full |
| worker | backend:latest | N/A | N/A |
| frontend | frontend:latest | 3000 | GET / |
| postgres | postgres:15-alpine | 5432 | N/A |
| redis | redis:7-alpine | 6379 | PING |

### 3. Environment Parity Matrix

| Variable | Docker | Heroku | Railway | Fly.io |
|----------|--------|--------|---------|--------|
| APP_ENV | production | APP_ENV | APP_ENV | APP_ENV |
| DEBUG | false | DEBUG | DEBUG | DEBUG |
| SECRET_KEY | 32+ chars | SECRET_KEY | SECRET_KEY | SECRET_KEY |
| DATABASE_URL | auto | DATABASE_URL | DATABASE_URL | DATABASE_URL |
| REDIS_URL | auto | REDIS_URL | REDIS_URL | REDIS_URL |
| CELERY_BROKER_URL | auto | CELERY_BROKER_URL | CELERY_BROKER_URL | CELERY_BROKER_URL |
| CELERY_RESULT_BACKEND | auto | CELERY_RESULT_BACKEND | CELERY_RESULT_BACKEND | CELERY_RESULT_BACKEND |

### 4. CI/CD Pipeline Stages

```
┌─────────────────────────────────────────────────────────────────┐
│                        CI/CD PIPELINE                           │
├─────────────────────────────────────────────────────────────────┤
│  Stage 1: Test                                                  │
│  ├─ backend-tests (unit, lint, mypy, coverage)                │
│  ├─ frontend-tests (unit, lint, type-check, coverage)         │
│  ├─ backend-integration (integration tests)                    │
│  └─ security-scan (trivy, pip-audit, npm-audit)               │
│                                                                │
│  Stage 2: Build                                                 │
│  ├─ docker/build-push-action (backend, worker, frontend)      │
│  └─ cache: GHA cache (type=gha, mode=max)                     │
│                                                                │
│  Stage 3: Deploy                                                │
│  ├─ deploy-staging (develop branch, environment: staging)     │
│  └─ deploy-production (main branch, environment: production)  │
│                                                                │
│  Stage 4: Quality Gate                                          │
│  └─ all jobs must pass before deployment                      │
└─────────────────────────────────────────────────────────────────┘
```

### 5. Platform-Specific Deployment Configurations

#### Heroku (Container Stack)
```yaml
# heroku.yml (optional, for container deployments)
container:
  image: ghcr.io/SimonMukui/aiodds/backend:latest
  credentials:
    username: github-actions[bot]
    password: ${{ secrets.GITHUB_TOKEN }}
```

**Environment Setup**:
```bash
# Create app
heroku create aiodds

# Set stack
heroku stack:set container

# Set config vars
heroku config:set APP_ENV=production DEBUG=false SECRET_KEY=<32+chars>
heroku config:set DATABASE_URL=<postgres-url>
heroku config:set REDIS_URL=<redis-url>
heroku config:set CELERY_BROKER_URL=redis://redis:6379/0
heroku config:set CELERY_RESULT_BACKEND=redis://redis:6379/0

# Deploy
git push heroku main
heroku docker:compose up
```

#### Railway
```bash
# Link repository (done once)
railway link

# Environment variables auto-injected from .env
# Or set manually:
railway variables set APP_ENV=production
railway variables set DEBUG=false
railway variables set SECRET_KEY=<32+chars>
railway variables set DATABASE_URL=<url>
railway variables set REDIS_URL=<url>
```

#### Fly.io
```toml
# fly.toml
app = "aiodds"

[build]
  dockerfile = "backend/Dockerfile"

[env]
  APP_ENV = "production"
  DEBUG = "false"
  SECRET_KEY = "<32+chars>"
  DATABASE_URL = "<postgres-url>"
  REDIS_URL = "<redis-url>"
  CELERY_BROKER_URL = "redis://<redis-internal>:6379/0"
  CELERY_RESULT_BACKEND = "redis://<redis-internal>:6379/0"
```

#### Docker Compose (Self-Hosted)
```yaml
# docker-compose.yml - Production mode
services:
  app:
    image: ghcr.io/SimonMukui/aiodds/backend:latest
    restart: unless-stopped
    environment:
      - APP_ENV=production
      - DEBUG=false
      - SECRET_KEY=${SECRET_KEY}
      - DATABASE_URL=postgresql+asyncpg://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/0
      - CELERY_RESULT_BACKEND=redis://redis:6379/0
    depends_on:
      - redis
      - postgres

  worker:
    image: ghcr.io/SimonMukui/aiodds/worker:latest
    restart: unless-stopped
    command: celery -A app.workers.celery worker --log-level=info
    environment: [...same as app...]

  frontend:
    image: ghcr.io/SimonMukui/aiodds/frontend:latest
    restart: unless-stopped
    ports:
      - "3000:3000"
```

### 6. Health Endpoints

| Endpoint | Purpose | Platform |
|----------|---------|----------|
| GET /health | Basic liveness | All |
| GET /health/db | Database connectivity | All |
| GET /health/redis | Redis connectivity | All |
| GET /health/full | All dependencies | All |
| GET / | Frontend (if served by app) | All |
| /docs | API documentation | All |
| /flower | Celery monitoring | Port 5555 |

### 7. Environment Variables Configuration File

Create `/config/environment-template.yml`:

```yaml
# AIOdds Environment Configuration Template
# Copy to .env and fill in values

# Application
APP_ENV: production
DEBUG: "false"
SECRET_KEY: "<CHANGE_ME_32_PLUS_CHARACTERS>"

# Database (PostgreSQL)
DATABASE_URL: "postgresql+asyncpg://USER:PASSWORD@HOST:5432/DBNAME"
DB_USER: postgres
DB_PASSWORD: "<password>"
DB_HOST: localhost
DB_PORT: 5432
DB_NAME: aiodds

# Redis
REDIS_URL: "redis://localhost:6379/0"

# Celery
CELERY_BROKER_URL: "redis://localhost:6379/0"
CELERY_RESULT_BACKEND: "redis://localhost:6379/0"
CELERY_TASK_TRACK_STARTED: "true"
CELERY_TASK_TIME_LIMIT: "300"

# API Endpoints (auto-populated from above)
# NO NEED TO SET - derived from DATABASE_URL and REDIS_URL
```

### 8. Deployment Scripts

#### scripts/deploy/heroku.sh
```bash
#!/bin/bash
set -e

APP_NAME=${1:-aiodds}

echo "Deploying to Heroku: $APP_NAME"

# Create app if needed
heroku apps:info -a $APP_NAME 2>/dev/null || heroku create $APP_NAME

# Set stack
heroku stack:set container -a $APP_NAME

# Set environment variables
heroku config:set APP_ENV=production -a $APP_NAME
heroku config:set DEBUG=false -a $APP_NAME
heroku config:set SECRET_KEY=${SECRET_KEY:-changeme} -a $APP_NAME
heroku config:set DATABASE_URL=${DATABASE_URL} -a $APP_NAME
heroku config:set REDIS_URL=${REDIS_URL} -a $APP_NAME
heroku config:set CELERY_BROKER_URL=${CELERY_BROKER_URL:-redis://redis:6379/0} -a $APP_NAME
heroku config:set CELERY_RESULT_BACKEND=${CELERY_RESULT_BACKEND:-redis://redis:6379/0} -a $APP_NAME

# Deploy
git push heroku main

# Release database migrations
heroku run alembic upgrade head -a $APP_NAME

echo "Deployment complete!"
```

#### scripts/deploy/railway.sh
```bash
#!/bin/bash
set -e

echo "Deploying to Railway..."

# Link if not already linked
railway link 2>/dev/null || true

# Set environment variables from .env
while IFS='=' read -r key value; do
  if [[ ! $key =~ ^#.* ]] && [[ -n $key ]]; then
    railway variables set $key "$value"
  fi
done < .env

# Deploy
railway up

echo "Deployment complete!"
```

#### scripts/deploy/fly.sh
```bash
#!/bin/bash
set -e

APP_NAME=${1:-aiodds}

echo "Deploying to Fly.io: $APP_NAME"

# Launch if not exists
fly apps list 2>/dev/null | grep -q $APP_NAME || fly launch --name $APP_NAME

# Set environment variables
fly env set APP_ENV=production -a $APP_NAME
fly env set DEBUG=false -a $APP_NAME
fly env set SECRET_KEY=${SECRET_KEY:-changeme} -a $APP_NAME
fly env set DATABASE_URL=${DATABASE_URL} -a $APP_NAME
fly env set REDIS_URL=${REDIS_URL} -a $APP_NAME
fly env set CELERY_BROKER_URL=${CELERY_BROKER_URL:-redis://redis:6379/0} -a $APP_NAME
fly env set CELERY_RESULT_BACKEND=${CELERY_RESULT_BACKEND:-redis://redis:6379/0} -a $APP_NAME

# Deploy
fly deploy -a $APP_NAME

echo "Deployment complete!"
```

### 9. Monitoring & Observability

**Logging**:
- Production: JSON format (configurable via `log_format=json`)
- Logs emitted to stdout/stderr
- Access via platform CLI:
  - Heroku: `heroku logs -t`
  - Railway: Dashboard → Logs tab
  - Fly.io: `fly logs`
  - Docker: `docker-compose logs -f`

**Metrics**:
- FastAPI metrics at `/metrics` (Prometheus format)
- Redis metrics via INFO command
- Database metrics via pg_stat_statements

**Alerting**:
- Health check endpoints return 200 when healthy
- Set up platform-specific alerts:
  - Heroku: Papertrail + add-on
  - Railway: Built-in monitoring
  - Fly.io: Grafana integration

### 10. Rollback Strategy

| Platform | Rollback Command | Notes |
|----------|------------------|-------|
| Docker Compose | `docker-compose down && docker-compose up` | Redeploy previous image tag |
| Heroku | `heroku rollback` | To previous release |
| Railway | Dashboard rollback | Auto-rollback on failure |
| Fly.io | `fly deploy --rollback` | Or deploy previous version |

### 11. Production Checklist

- [ ] `SECRET_KEY` is 32+ characters, unique per environment
- [ ] Database migrations applied (`alembic upgrade head`)
- [ ] Redis connectivity verified
- [ ] All environment variables set consistently
- [ ] Health endpoints responding (GET /health, /health/db, /health/redis, /health/full)
- [ ] API docs accessible (GET /docs)
- [ ] WebSocket endpoint functional (GET /ws)
- [ ] Celery worker running (if using tasks)
- [ ] Flower monitoring accessible (port 5555, if needed)
- [ ] Rate limiting configured (if exposed to internet)
- [ ] HTTPS enforced (via platform or reverse proxy)

### 12. Secrets Management

| Platform | Method | Notes |
|----------|--------|-------|
| Docker | .env file | Never commit to version control |
| Heroku | Config vars | Dashboard or CLI |
| Railway | Variables | Dashboard or CLI |
| Fly.io | Secrets | `fly secrets set` |

---

## Appendix: File Locations

| File | Purpose |
|------|---------|
| `backend/Dockerfile` | Main application image |
| `backend/docker-compose.yml` | Local development stack |
| `backend/.env` | Environment variables (gitignored) |
| `.github/workflows/ci.yml` | CI/CD pipeline |
| `backend/app/main.py` | FastAPI application entry |
| `backend/app/workers/celery.py` | Celery configuration |
| `backend/app/api/v1/health.py` | Health endpoints |
| `backend/app/core/config.py` | Application settings |