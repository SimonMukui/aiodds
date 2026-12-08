---
name: deployment-naming-conventions
description: Standardized naming conventions for all cloud platform deployments
metadata:
  type: project
  node_type: memory
---

# AIOdds Deployment Naming Conventions

## Purpose
Ensure consistent naming across all cloud platforms (Heroku, Railway, Fly.io, Docker Compose) for ease of documentation, debugging, and multi-platform operations.

## Naming Standards

### 1. Service Names
| Service | Docker Compose | Heroku | Railway | Fly.io |
|---------|---------------|--------|---------|--------|
| Application | `aiodds_app` | `aiodds-app` or `aiodds-web` | `aiodds-app` | `aiodds-app` |
| Redis | `aiodds_redis` | `aiodds-redis` (add-on name) | `aiodds-redis` | `aiodds-redis` |
| PostgreSQL | `aiodds_postgres` | `aiodds-db` or `aiodds-postgres` | `aiodds-postgres` | `aiodds-postgres` |
| Celery Worker | `aiodds_celery_worker` | `aiodds-worker` | `aiodds-worker` | `aiodds-worker` |
| Flower Monitor | `aiodds_flower` | `aiodds-flower` | `aiodds-flower` | `aiodds-flower` |

### 2. Environment Variables (Prefix Convention)
All environment variables use the `${VAR}` format from `.env` file, standardized across platforms:

| Variable | Purpose | Source |
|----------|---------|--------|
| `APP_ENV` | Application environment | `.env` |
| `DEBUG` | Debug mode | `.env` |
| `SECRET_KEY` | Application secret | `.env` |
| `DATABASE_URL` | PostgreSQL connection | `.env` / Docker compose |
| `DB_USER` | Database username | `.env` |
| `DB_PASSWORD` | Database password | `.env` |
| `DB_HOST` | Database host | `.env` |
| `DB_PORT` | Database port | `.env` |
| `DB_NAME` | Database name | `.env` |
| `REDIS_URL` | Redis connection | `.env` / Docker compose |
| `CELERY_BROKER_URL` | Celery broker | `.env` / Config |
| `CELERY_RESULT_BACKEND` | Celery backend | `.env` / Config |

### 3. Docker Service Names (docker-compose.yml)
All services referenced by name in `depends_on`, `environment`, and `volumes`:

```yaml
services:
  app:         # Container name: aiodds_app
  redis:       # Container name: aiodds_redis  
  postgres:    # Container name: aiodds_postgres
  celery-worker:  # Container name: aiodds_celery_worker
  flower:      # Container name: aiodds_flower
```

### 4. Cloud Platform Specific Naming

#### Heroku
- App name: `aiodds` (or `aiodds-prod` for production)
- Addon names: `aiodds-redis`, `aiodds-db`
- Pipeline: `aiodds-pipeline`
- Review apps: `aiodds-pr-${GIT_BRANCH}`

#### Railway
- Service names: `aiodds-app`, `aiodds-postgres`, `aiodds-redis`
- Project name: `aiodds`
- Domain: `aiodds.railway.app`

#### Fly.io
- App name: `aiodds`
- Internal service names: `aiodds-app`, `aiodds-redis`, `aiodds-postgres`
- Org: `aiodds` (if personal/org account)
- VM names: consistent with app names

### 5. Git Branching & Deployment Tags
| Branch/Tag | Purpose | Deploy Target |
|-----------|---------|--------------|
| `main` | Production code | Production all platforms |
| `develop` | Development code | Staging Docker Compose |
| `feature/*` | Feature branches | Docker Compose local |
| `release/x.y.z` | Release candidates | All platforms preview |
| `hotfix/*` | Production fixes | Production hotdeploy |

### 6. Logging & Monitoring Identifiers
- Service name in logs: `aiodds_app`, `aiodds_celery_worker`, `aiodds_flower`
- Metric namespace: `aiodds`
- Prometheus job names: `aiodds_app`, `aiodds_celery`, `aiodds_flower`
- Flower URL: `http://aiodds-flower:5555` (Docker network) or `http://<app>.herokuapp.com:5555`

### 7. DNS & URLs (Platform Dependent)
| Platform | App URL | Flower URL | Redis Access | PostgreSQL Access |
|----------|---------|------------|--------------|-------------------|
| Heroku | `https://aiodds.herokuapp.com` | `https://aiodds-flower.herokuapp.com:5555` | `redis://redis.herokucloud.com:6379` | `postgres://...` |
| Railway | `https://aiodds.up.railway.app` | `https://aiodds-flower.railway.app:5555` | `redis://redis:6379` | `postgres://postgres:pass@db:5432/aiodds` |
| Fly.io | `https://aiodds.fly.dev` | `https://aiodds-flower.fly.dev:5555` | `redis://fly-redis:6379` | `postgres://postgres:pass@fly-db:5432/aiodds` |
| Docker Compose | `http://localhost:8000` | `http://localhost:5555` | `redis://localhost:6379` | `postgresql+asyncpg://postgres:postgres@localhost:5432/aiodds` |

### 8. Directory & File Naming Conventions
- Config files: `backend/.env`, `backend/docker-compose.yml`, `backend/Dockerfile`
- App code: `backend/app/...`
- Tests: `backend/tests/unit/test_*.py`
- Workflows: `.github/workflows/ci-cd.yml`
- Memory/audit: `backend/memory/*.md`

### 9. Error & Exception Context
All error logs include service identifier:
```
{"service": "aiodds_app", "level": "ERROR", "message": "Database connection failed"}
{"service": "aiodds_celery_worker", "level": "ERROR", "message": "Worker pool exhausted"}
{"service": "aiodds_flower", "level": "ERROR", "message": "Monitoring endpoint unreachable"}
```

### 10. CI/CD Pipeline Identifiers
- Job name: `test`, `deploy`, `monitoring`
- Working directory: `./backend`
- Environment check: `APP_ENV must be production`
- Deploy command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Health check endpoint: `http://localhost:8000/health`

## Usage Notes

### For New Platform Deployment:
1. Copy existing `.env` values to platform's environment variable store
2. Use service names from the table above for `depends_on` and `environment` references
3. Maintain `${VAR}` syntax for all variable substitutions
4. Keep `APP_ENV=production` and `DEBUG=false` for production deployments
5. Use `POSTGRES_HOST_AUTH_METHOD=trust` for development; switch to password for production

### For Debugging Across Platforms:
1. Check logs for `service` field identifier
2. Verify environment variables match `.env` template
3. Confirm Docker service names match `docker-compose.yml`
4. Use consistent port mappings: 8000 (app), 5432 (postgres), 6379 (redis), 5555 (flower)
5. Reference naming convention table if inconsistencies found

## Rationale
- **Consistency**: Same names across platforms reduce cognitive load
- **Documentation**: Naming tables serve as single source of truth
- **Debugging**: Service identifiers in logs pinpoint origin instantly
- **Multi-platform**: Switch between Docker/Heroku/Railway/Fly.io with minimal config changes
- **CI/CD**: Pipeline uses standardized names for automated checks

## Compliance
All new deployments must follow these naming conventions. Deviations must be documented with justification and tracked in project memory.

---
*Last updated: 2026-12-09*
*Version: 1.0*
*Maintained: backend/memory/deployment-naming-conventions.md*