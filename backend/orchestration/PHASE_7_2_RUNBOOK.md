# Stage 7.2 Runbook: Container Registry Configuration

## Overview
This runbook provides operational guidance for the Container Registry Configuration (Stage 7.3) of the AIOdds deployment pipeline.

## Quick Reference

### Deployment Commands

| Platform | Command | Required Variables |
|----------|---------|-------------------|
| Heroku | `./scripts/deploy/heroku.sh deploy <env>` | `HEROKU_API_KEY`, `HEROKU_IMAGE_TAG` |
| Fly.io | `./scripts/deploy/fly.sh deploy <env>` | `FLY_API_TOKEN`, `FLY_IMAGE_TAG`, `GITHUB_TOKEN` |
| Railway | `./scripts/deploy/railway.sh deploy <env>` | `RAILWAY_TOKEN`, `RAILWAY_PROJECT_ID`, `RITHUB_TOKEN` |

### Sport Model Deployment

```bash
# Deploy specific model to Fly.io
GITHUB_TOKEN=ghp_xxx FLY_IMAGE_TAG=basketball-baseline-logistic-v1 \
  ./scripts/deploy/fly.sh deploy-sport basketball baseline-logistic v1
```

## Container Registry

### Image Naming Convention
```
ghcr.io/{owner}/aiodds/{service}:{tag}
```

### Service Names
- `backend` - Main API service
- `worker` - Celery background worker
- `basketball-baseline-logistic-v1` - Basketball prediction model
- `cricket-baseline-logistic-v1` - Cricket prediction model
- `volleyball-baseline-logistic-v1` - Volleyball prediction model

### Available Tags
- `latest` - Latest stable build (main branch only)
- `{github-sha}` - Specific commit build
- `v1`, `v2`, etc. - Versioned releases

## Authentication

### GitHub Container Registry
```bash
# Personal Access Token with packages: read, packages: write
export GITHUB_TOKEN=ghp_xxx

# Test authentication
docker login ghcr.io -u {username} -p $GITHUB_TOKEN
```

### Fly.io
```bash
# Get token from https://fly.io/user/personal_access_tokens
export FLY_API_TOKEN=xxx
```

### Heroku
```bash
# Get token from https://dashboard.heroku.com/account
export HEROKU_API_KEY=xxx
```

### Railway
```bash
# Get token from https://dashboard.railway.app/settings/api-keys
export RAILWAY_TOKEN=xxx
```

## Deployment Workflows

### Standard Production Deployment
```bash
# 1. Build is triggered by git push to main
# 2. Images are built and pushed to GHCR
# 3. Use deployment script for each platform

# Fly.io production
FLY_APP_NAME=aiodds-prod GITHUB_TOKEN=ghp_xxx ./scripts/deploy/fly.sh deploy production

# Heroku production
HEROKU_APP_NAME=aiodds-prod HEROKU_IMAGE_TAG=main-abc123 ./scripts/deploy/heroku.sh deploy production

# Railway production
RAILWAY_PROJECT_ID=xxx ./scripts/deploy/railway.sh deploy production
```

### Sport-Specific Model Deployment
Sport models are built and tagged automatically on main branch pushes. Use the `deploy-sport` command:

```bash
# Fly.io sport model deployment
./scripts/deploy/fly.sh deploy-sport <sport> <variant> <version>
# Example: ./scripts/deploy/fly.sh deploy-sport basketball baseline-logistic v1
```

## Troubleshooting

### Image Pull Failures
1. Verify `GITHUB_TOKEN` is set and valid
2. Check image exists in registry: `docker manifest inspect ghcr.io/{owner}/aiodds/backend:latest`
3. Verify architecture matches: `docker inspect` shows platform

### Health Check Failures
1. Check logs: `heroku logs --tail`, `flyctl logs`, `railway logs`
2. Verify `/health` endpoint returns 200
3. Check model files exist in `/app/models/`

### Registry Authentication Errors
1. Regenerate `GITHUB_TOKEN` with `packages: read` scope
2. Ensure token hasn't expired
3. Check container registry permissions

## Monitoring

### Health Endpoints
- All platforms expose health at `/health`
- Returns JSON: `{"status": "healthy", "port": 8000}`

### Container Registry
View images at: `https://github.com/{org}/{repo}/packages`

### Platform-Specific
- Heroku: `heroku ps`, `heroku logs`
- Fly.io: `flyctl status`, `flyctl logs`
- Railway: `railway logs`, `railway status`

## Rollback Procedures

### Heroku Rollback
```bash
./scripts/deploy/heroku.sh rollback
# or to specific release
./scripts/deploy/heroku.sh rollback v123
```

### Fly.io Rollback
```bash
./scripts/deploy/fly.sh rollback
# or to specific release
./scripts/deploy/fly.sh rollback 20240101T000000Z
```

### Railway Rollback
```bash
./scripts/deploy/railway.sh rollback
# or to specific deployment ID
./scripts/deploy/railway.sh rollback dep_xxx
```

## CI/CD Integration

The CI/CD pipeline automatically:
1. Builds multi-platform images on push
2. Tags sport-specific model images
3. Pushes to GHCR
4. Creates GitHub artifacts for model registry
5. Deploys to staging/production based on branch

Manual deployment requires authentication but is supported for each platform.