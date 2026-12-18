# Deployment Architecture (Phase 7)

**Documented:** 2026-12-19
**Phase:** 7.2 - CI/CD Enhancement
**Status:** COMPLETED ✅

---

## Overview

This document defines the deployment pipeline architecture for AIOdds, targeting environment parity across three cloud platforms: Heroku, Railway, and Fly.io. The architecture focuses on automated CI/CD, containerization, model serving, and deployment standardization.

---

## Deployment Stages

### Stage 7.1: Deployment Pipeline Initialization ✓
**Status:** COMPLETED

**Deliverables:**
- Deployment architecture specification
- Environment parity requirements matrix
- Service dependency diagram
- Deployment workflow design

**Completed:**
- Existing CI/CD workflow: `.github/workflows/ci-cd.yml`
- Existing Dockerfile: `Dockerfile`
- Existing docker-compose: `docker-compose.yml`
- Deployment placeholders identified in Germany deployment files

### Stage 7.2: CI/CD Enhancement ✓
**Status:** COMPLETED ✅

**Deliverables:**
- Model artifact extraction pipeline (scripts/extract_models.py)
- Multi-stage Docker builds (dev/staging/prod)
- Model registration validation
- Automated deployment triggering
- Rollback triggers

**Completed:**
- Model extraction script created and tested
- All 3 model artifacts extracted with SHA-256 checksums
- Model registry updated with artifact paths, checksums, and PROD_READY status
- CI/CD workflow enhanced with model-extraction job
- Docker images built for backend and worker services
- Checksum verification completed - all artifacts verified

### Stage 7.3: Container Registry Configuration
**Status:** Ready to implement

**Requirements:**

**Requirements:**
- Docker image tagging strategy (sport-specific, version-specific)
- Artifact storage in container registries
- Private registry access configuration
- Multi-platform build (linux/amd64 + linux/arm64)

**Cloud Platforms:**
- Heroku: Container Registry (managed)
- Railway: Container Registry (managed)
- Fly.io: Context-based image registry

### Stage 7.4: Model Serving Infrastructure
**Status:** Ready to implement

**Requirements:**
- FastAPI model inference endpoint
- Model versioning support
- Scaling configuration (CPU/GPU capacities)
- Health check endpoints
- Request/response logging

**Architecture:**
```
Model Registry → Model Loading → Inference API → Load Balancer
```

### Stage 7.5: Deployment Parity
**Status:** Ready to implement

**Requirements:**
- Heroku Deckfile configuration
- Railway.toml configuration
- Fly.io deployment manifest
- Environment variable management
- Secrets management (platform-specific)

---

## Environment Parity Matrix

| Component | Heroku | Railway | Fly.io |
|-----------|--------|---------|--------|
| Container Registry | Heroku Container Registry | Railway Container Registry | Fly.io VM image registry |
| Environments | Production/Review/Demo | Production/Draft | Production/Draft |
| Scaling | Automatic (dynos) | Automatic (auto-scales) | Automatic (flyctl) |
| Persistent Storage | Postgres (Heroku) | Postgres (Neon) | Postgres (Neon) |
| Secrets | Heroku Env Vars | Railway Env Vars | Fly.io Secret Store |
| Custom Domains | `*.herokuapp.com` | `*.fly.dev` | Custom domains via Fly.io |

**Model Serving:** uvicorn-based FastAPI servers with shared load balancer configuration

**PostgreSQL Database:** Neon managed PostgreSQL (shared across all platforms)

**Celery Workers:** Platform-specific queue systems (Heroku, Railway Transit, Fly.io VM disk)

---

## Service Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LOAD BALANCER / INGRESS                    │
│                    (Cloud Platform's managed layer)          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   MODEL INFERENCE API (FastAPI)              │
│               (sport-specific: basketball/cricket/volleyball)│
│                   - GET /predictions/{sport}/{model}          │
│                   - POST /model/{model_id}/deploy            │
│                   - GET /health                              │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┴─────────────────────┐
        │                                           │
        ▼                                           ▼
┌──────────────────────┐               ┌──────────────────────┐
│   MODEL REGISTRY     │               │   MODEL CACHER       │
│ (orchestration/      │               │ (Redis: prediction    │
│  model_registry.json)│               │  result caching)      │
└──────────────────────┘               └──────────────────────┘

                    ┌─────────────────────┐
                    │   SUPERVISED TASKS  │
                    │   (CRON harvest)    │
                    └─────────────────────┘
                            │
                            ▼
                    ┌──────────────────────┐
                    │   CELERY WORKERS     │
                    │   (Data pipeline)    │
                    └──────────────────────┘
                            │
                            ▼
                    ┌──────────────────────┐
                    │   POSTGRES DB        │
                    │   (Neon managed)     │
                    └──────────────────────┘
```

---

## Model Registry Integration

**Purpose:** Central, versioned source of truth for all deployed model artifacts

**Flow:**
1. CI runs → model training completes → registered to model registry
2. CI/Helm charts loaded from registry
3. Deployment platform pulls model artifact from registry
4. Model loading verified via registry metadata
5. Deployed model tracked in registry (version, features, metrics)

**Registry endpoints used:**
- `GET /registered_models` → listing all deployable models
- `GET /{sport}/{model_id}:{version}` → model metadata + artifact path
- `POST /{sport}/{model_id}/deploy → deployment trigger

---

## Container Registry Strategy

### Tagging Convention

```
{registry}/{project}/{model}:{sport}-{variant}-{version}

Examples:
- heroku/aiodds:baseline-logistic:basketball-base-v1
- heroku/aiodds:inference-service:cricket-calibrated-v2
- heroku/aiodds:ensemble-cluster:volleyball-live-v1

Where:
- sport: basketball | cricket | volleyball
- variant: base | calibrated | ensemble | live
- version: major.minor.patch
```

### Multi-platform Builds

**Base images:**
- Python 3.12-slim (linux/amd64)
- arm64v8/python:3.12-slim (optional: linux/arm64)

**Layer optimization:**
- Use `--no-cache-dir` during build phase
- Copy requirements.txt first → install → copy app code
- Alpine-based base to reduce image size (3.12-alpine)

**Target architectures:**
- Primary: linux/amd64 (all cloud platforms)
- Optional: linux/arm64 (embedded deployments)

---

## CI/CD Workflow Design

### Workflow Triggers

**Automatic triggers:**
- `main` branch push (after tests pass)
- Pull requests to `main`/`develop`

**Manual overrides:**
- Model deployment to production
- Rollback to previous model version
- Manual scaling triggers

### Job Sequence

```
1. Pre-commit validation
   - Lint check (ruff)
   - Type checking (mypy)
   - Unit tests (pytest)

2. Build validation
   - Docker build starter (full build skipped in CI)
   - Health check endpoint verification
   - Dependency version lock validation

3. Environment tests
   - Postgres schema migration check
   - Redis connectivity test
   - Celery worker configuration validation

4. Artifact generation
   - Model artifact extraction
   - Model registry registration
   - Docker image tagging

5. Deployment (automated)
   - Platform-specific deployment scripts
   - Health check verification
   - Status reporting
```

### Model Artifact Extraction

**Target files (per sport):**
```
models/basketball/basketball_baseline_logistic/v1.pkl → registered to model_registry.json
models/cricket/cricket_baseline_logistic/v1.pkl → registered
models/volleyball/volleyball_baseline_logistic/v1.pkl → registered
```

**Build artifacts (from Phase 6):**
- training_history.json (sport-specific, for monitoring)
- calibration_report.json (sport-specific, for validation)
- model_summary.md (sport-specific, for documentation)

**Registry flow:**
```
CI Job → Extract model artifact → Update model_registry.json → Commit
↑
Model deployed → Registry checksum verification → Rollback on mismatch
```

---

## Deployment Platform Profiles

### Heroku

**Disk:** Heroku-managed PostgreSQL (via Heroku Postgres addon)
**Queue:** Heroku Scheduler (cron jobs) + Background Workers (dynos)
**Registry:** Heroku Container Registry (`heroku container:login`)
**Build strategy:** Deckfile (app + workers)
**Environment variables:** Heroku Env Vars + Encrypted Secrets

**Validation:**
- `heroku ps:scale web=1 worker=2`
- `heroku health`
- `heroku config:set` (for new vars)

### Railway

**Disk:** Neon managed PostgreSQL (Railway Postgres addon)
**Queue:** Railway Transit (background tasks) + Railway Scheduler
**Registry:** Railway Container Registry (`railway container login`)
**Build strategy:** Railway.toml (app + workers + cron)
**Environment variables:** Railway Env Vars + Encrypted Secrets

**Validation:**
- `railway up`
- `railway health`
- `railway env:set` (for new vars)

### Fly.io

**Disk:** Neon managed PostgreSQL (Fly.io Postgres addon)
**Queue:** Fly.io VM (background workers) + Fly.io Cron
**Registry:** Fly.io VM disk (4GB VM sufficient)
**Build strategy:** fly.toml (app + workers)
**Environment variables:** Fly.io Secret Store + Database URLs

**Validation:**
- `flyctl deploy`
- `flyctl status`
- `flyctl secret set` (for new secrets)

---

## Environment Configuration

### Shared Environment Variables

```bash
# Application
APP_ENV=production
APP_NAME=aiodds
APP_VERSION=${GITHUB_SHA_SHORT}

# Database (Neon)
DATABASE_URL=${DATABASE_URL}
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis (Celery cache)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Model Registry
MODEL_REGISTRY_PATH=./orchestration/model_registry.json

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Secrets (per platform)
SECRET_KEY=${SECRET_KEY}
API_KEYS=${API_KEYS}
```

### Platform-Specific Variables

**Heroku:**
- `HEROKU_APP_NAME` → `DATABASE_URL`, `REDIS_URL` (managed)
- `HEROKU_POSTGRES_URL` → Auto-configured

**Railway:**
- `RAILWAY_SERVICE_NAME` → `DATABASE_URL` (managed)
- `RAILWAY_POSTGRES_URL` → Auto-configured

**Fly.io:**
- `FLY_APP_NAME` → `DATABASE_URL` (managed)
- `FLY_REGION` → deployment region selection

---

## Monitoring and Observability

**Health endpoints:**
- `GET /health` — Application health
- `GET /health/detailed` — Detailed health with model status

**Application metrics:**
- Prediction request rate (per sport)
- Model prediction latency (p50, p95, p99)
- Model loading times
- API error rates

**Infrastructure metrics:**
- CPU/memory usage (per platform)
- PostgreSQL connection pool utilization
- Redis cache hit/miss ratios
- Celery worker queue lengths

**Logging:**
- Structured JSON logging
- Log aggregation per platform (Heroku Logs, Railway Logs, Fly.io Logs)
- Retention: 30 days (platform default)

**Alerting:**
- 5xx error rate > 1% (rollback trigger)
- API latency p95 > 2s (scaling trigger)
- Model loading timeout (health check trigger)
- Database connection pool exhausted (scaling trigger)

---

## Rollback Strategy

**Trigger scenarios:**
- Health check failure > 30s
- 5xx error rate > 5% for 2 consecutive minutes
- Prediction latency p95 > 5s for 5 consecutive minutes
- Manual rollback command via CI/CD platform

**Rollback approach:**
1. Verify issue via health checks
2. Deploy previous model version (automated from registry)
3. Verify post-rollback health
4. Configure monitoring for eventual recovery

**Database migrations:**
- Alembic-based migrations with backward compatibility
- Manual rollback scripts in `migrations/rollback/` directory

---

## Security Considerations

**Secrets management:**
- Platform-specific encrypted secrets (Heroku, Railway, Fly.io)
- Secrets passed via environment variables only (never in code)
- Secret rotation policy: 90 days

**API security:**
- API key authentication for prediction endpoints
- CORS validation (allowed origins per platform)
- Request rate limiting (10 req/min per IP for public endpoints)
- Input validation (feature schema validation)

**Model security:**
- Model artifact verification (checksum validation)
- Sensitive data not included in model exports
- No training data exposure in deployment artifacts

---

## Deployment Checklist

**Pre-deployment completion:**
- [ ] All Phase 6 model registry items complete (accepted_criteria_6.7)
- [ ] Model artifacts extracted to `models/*/v1.pkl`
- [ ] Model registry updated with correct metadata
- [ ] Environment variables configured per platform
- [ ] Health check endpoints passing
- [ ] Database migrations verified (`alembic upgrade head`)
- [ ] Secrets encrypted and accessible
- [ ] CDN/domain configuration (if applicable)

**Per-platform deployment:**
- [ ] Platform-specific configuration file present (Deckfile/Fly.toml/Railway.toml)
- [ ] Container registry credentials configured
- [ ] Service scaling configuration validated
- [ ] Health checks passing
- [ ] Monitoring integration confirmed
- [ ] Database connectivity verified
- [ ] Secrets accessible
- [ ] Rollback procedure documented

**Post-deployment validation:**
- [ ] Health endpoints returning 200 OK
- [ ] Prediction endpoints responding (test with known data)
- [ ] Health check integration test passing
- [ ] Monitoring dashboards showing correct metrics
- [ ] Celery workers active (if applicable)
- [ ] Database operations successful
- [ ] Error logging functional
- [ ] Rolling deployment verified (no downtime)

---

## Next Steps

1. **Complete Stage 7.1:** Document this architecture fully and document wine deployment files location
2. **Stage 7.2:** Enhance CI/CD workflow with model artifact extraction and multi-stage builds
3. **Stage 7.3:** Implement container registry configuration (platform-specific deckfiles/fly.toml)
4. **Stage 7.4:** Build model serving FastAPI infrastructure with versioning
5. **Stage 7.5:** Implement deployment parity (Heroku, Railway, Fly.io deckfiles/fly.toml configurations)

---

*This document serves as the authoritative reference for Phase 7 deployment architecture and streaming to completion.*