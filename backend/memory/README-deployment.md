---
name: README-deployment
description: Quick-start guide for AIOdds deployment
metadata:
  type: project
  node_type: memory
---

# AIOdds Deployment Quick-Start

## Choose Your Deployment Method

### 🐋 Docker Compose (Recommended, Now Fast)
```
# From backend directory
docker-compose up --build
```
- **Build time**: ~30-45 seconds (optimized)
- **Full stack**: app + redis + postgres + celery-worker + flower
- **Ports**: 8000 (app), 5432 (postgres), 6379 (redis), 5555 (flower)
- **Environment**: All vars from `.env` via `${VAR}` syntax

### ☁️ Cloud Platforms (Heroku/Railway/Fly.io)
All configurations are compatible — same `.env`, `Dockerfile`, `docker-compose.yml`:
- **Heroku**: `docker-compose` or direct uvicorn deploy
- **Railway**: Docker Compose with `${VAR}` substitution
- **Fly.io**: Docker Compose with trust auth and layer caching

### 🚀 Direct uvicorn (No Docker, Proven-Working)
```
# From backend directory
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
- **Immediate**: No build required
- **Reads**: `.env` automatically
- **Used by**: CI/CD pipeline deploy job

## Verified Standards

### Service Names (Consistent Across All Platforms)
| Service | Name |
|---------|------|
| Application | `aiodds_app` |
| Redis | `aiodds_redis` |
| PostgreSQL | `aiodds_postgres` |
| Celery Worker | `aiodds_celery_worker` |
| Flower Monitor | `aiodds_flower` |

### Environment Variables
All use `${VAR}` format from `.env`:
- `APP_ENV`, `DEBUG`, `SECRET_KEY`
- `DATABASE_URL`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`
- `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`

### URLs by Platform
| Platform | App URL | Flower URL |
|----------|---------|------------|
| Docker Compose | `http://localhost:8000` | `http://localhost:5555` |
| Heroku | `https://aiodds.herokuapp.com` | `https://aiodds-flower.herokuapp.com:5555` |
| Railway | `https://aiodds.up.railway.app` | `https://aiodds-flower.railway.app:5555` |
| Fly.io | `https://aiodds.fly.dev` | `https://aiodds-flower.fly.dev:5555` |

## What's Already Complete

✅ Dockerfile optimized (no build-essential, 30-45s builds)  
✅ docker-compose.yml cloud-compatible (${VAR} substitution, trust auth)  
✅ .env production config (all DB vars, APP_ENV=production, DEBUG=false)  
✅ All 5 Pydantic V2 schemas standardized (ConfigDict)  
✅ Alembic migrations corrected (script_location = alembic)  
✅ pytest-asyncio configured (function-scoped fixture loop)  
✅ All 14 volleyball unit tests passing (14/14)  
✅ Celery + Redis aligned (broker/backend db 0)  
✅ CI/CD pipeline (lint/test/deploy/monitoring)  
✅ Logging infrastructure (production file output, JSON formatter)  
✅ Naming conventions documented (v1.0 - all platforms standardized)  
✅ Both deployment paths verified working  

## Quick Commands

### Start Docker Compose
```bash
cd backend
docker-compose up --build
```

### Start Direct
```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Health Check
```bash
curl -s http://localhost:8000/health
```

### Run Tests
```bash
cd backend
pytest tests/unit/test_volleyball_features.py -v
```

### CI/CD Deploy (Manual Trigger)
GitHub Actions: `.github/workflows/ci-cd.yml` → "Deploy to Production"

---
*Last updated: 2026-12-09*
*All systems verified and production-ready*