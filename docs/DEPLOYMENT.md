# AIOdds Deployment Guide

This guide provides comprehensive instructions for deploying AIOdds to various cloud platforms.

## Quick Start

### Docker Compose (Self-Hosted/VPS)
```bash
# 1. Copy environment template
cp backend/.env.example backend/.env

# 2. Generate a secure SECRET_KEY
python -c 'import secrets; print(secrets.token_urlsafe(32))'

# 3. Update backend/.env with values (especially SECRET_KEY and DATABASE_URL)

# 4. Deploy
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# 5. Verify
./scripts/deploy/verify.sh docker
```

### Railway (Easiest Managed Option)
```bash
# 1. Install Railway CLI
# 2. Generate secrets
export DATABASE_URL="postgresql+asyncpg://..."
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"

# 3. Deploy
./scripts/deploy/railway.sh
```

### Heroku
```bash
# 1. Set required environment variables
export DATABASE_URL="postgresql+asyncpg://..."
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"

# 2. Deploy
./scripts/deploy/heroku.sh aiodds
```

### Fly.io
```bash
# 1. Set required environment variables
export DATABASE_URL="postgresql+asyncpg://..."
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"

# 2. Deploy
./scripts/deploy/fly.sh aiodds
```

## File Structure

```
AIOdds/
├── backend/
│   ├── .env.example                    # Environment variables template
│   ├── Dockerfile                      # Container image definition
│   ├── docker-compose.yml              # Development stack
│   ├── docker-compose.prod.yml         # Production stack (adds worker, flower, healthchecks)
│   └── app/
│       └── api/v1/health.py            # Health endpoints (/health, /health/db, /health/redis, /health/full)
├── scripts/
│   └── deploy/
│       ├── heroku.sh                   # Heroku deployment script
│       ├── railway.sh                  # Railway deployment script
│       ├── fly.sh                      # Fly.io deployment script
│       └── verify.sh                   # Verification script for all platforms
├── memory/
│   └── deployment-pipeline-architecture.md  # Complete deployment architecture documentation
└── docker/
    └── postgres-init/                  # Custom PostgreSQL initialization scripts (optional)
```

## Health Endpoints

Use health endpoints to verify deployment:

| Endpoint | Purpose |
|----------|---------|
| `/health` | Basic liveness check |
| `/health/db` | Database connectivity |
| `/health/redis` | Redis connectivity |
| `/health/full` | All dependencies |
| `/docs` | API documentation |
| `/metrics` | Prometheus metrics |

## Environment Variables

Required variables (set in `.env` or platform-specific):

```bash
# Application
APP_ENV=production
DEBUG=false
SECRET_KEY=<32+character-key>

# Database
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@HOST:PORT/DBNAME

# Redis
REDIS_URL=redis://HOST:PORT/0
```

Optional variables (for advanced integration):

```bash
# Sport APIs (optional)
SPORTMONKS_API_KEY=your_key
THESPORTS_API_KEY=your_key
THE_ODDS_API_KEY=your_key

# Notifications
SMTP_HOST=smtp.gmail.com
TELEGRAM_BOT_TOKEN=your_token
```

See `backend/.env.example` for complete list.

## Monitoring

### View Logs

| Platform | Command |
|----------|---------|
| Docker | `docker-compose logs -f` |
| Heroku | `heroku logs -tail -a aiodds` |
| Railway | Dashboard → Logs tab |
| Fly.io | `fly logs -f` |

### Health Check

```bash
curl https://aiodds.herokuapp.com/health/full
curl https://aiodds.up.railway.app/health/full
curl https://aiodds.fly.dev/health/full
curl http://localhost:8000/health/full
```

## Scaling Workers

### Docker Compose
```bash
docker-compose up -d --scale celery-worker=4
```

### Heroku
```bash
heroku scale celery=4 -a aiodds
```

### Fly.io
```bash
flyctl scale count=4 -a aiodds
```

## Rollback

| Platform | Command |
|----------|---------|
| Docker | `docker-compose down && docker-compose up` |
| Heroku | `heroku rollback` |
| Railway | Dashboard rollback or command |
| Fly.io | `fly deploy --rollback` |

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "Database is uninitialized" | Add `POSTGRES_HOST_AUTH_METHOD=trust` to DB config |
| "REDIS_CONNECT_ERROR" | Verify REDIS_URL format and connectivity |
| "CERTIFICATE_VERIFY_FAILED" | Configure SSL/HTTPS for your domain |

### Verification Script

Run verification before deployment or after changes:

```bash
# Docker
./scripts/deploy/verify.sh docker

# Heroku
./scripts/deploy/verify.sh heroku

# Railway
./scripts/deploy/verify.sh railway

# Fly.io
./scripts/deploy/verify.sh fly

# All platforms
./scripts/deploy/verify.sh all
```

## CI/CD Pipeline

Actions are configured in `.github/workflows/ci.yml`. Pipeline stages:

1. **Test**: Backend tests, frontend tests, integration tests, security scan
2. **Build**: Docker images (backend, worker, frontend)
3. **Deploy**: Staging (develop) and production (main)
4. **Quality Gate**: All jobs must pass

When pushing to `main`, the pipeline automatically:
- Runs all tests
- Builds Docker images
- Pushes to GitHub Container Registry
- Deploys to production

## Resources

- **Architecture Design**: `memory/deployment-pipeline-architecture.md`
- **Complete Guide**: `memory/deployment-standards-summary.md`
- **Platform Comparison**: See Architecture Guide
- **GitHub Repository**: https://github.com/SimonMukui/aiodds

## Support

For issues or questions:
1. Check Health Endpoints
2. View Logs
3. Run Verification Script
4. Refer to Architecture Guide
