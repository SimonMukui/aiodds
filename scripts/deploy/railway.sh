#!/bin/bash
# Railway Deployment Script for AIOdds
# Supports staging and production deployments with rollback
# Container Registry Configuration (Stage 7.3)

set -euo pipefail

# Configuration
PROJECT_ID="${RAILWAY_PROJECT_ID:-}"
SERVICE_NAME="${RAILWAY_SERVICE_NAME:-backend}"
RAILWAY_ENV="${RAILWAY_ENV:-production}"
IMAGE_TAG="${RAILWAY_IMAGE_TAG:-latest}"

# Container Registry
GHCR_REGISTRY="${GHCR_REGISTRY:-ghcr.io}"
GHCR_OWNER="${GHCR_OWNER:-${GITHUB_REPOSITORY_OWNER:-aiodds}}"
IMAGE_NAME="${GHCR_OWNER}/aiodds"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    command -v railway >/dev/null 2>&1 || {
        log_error "Railway CLI not found. Please install from https://docs.railway.app/reference/cli"
        log_info "Install with: npm install -g railway-cli"
        exit 1
    }

    if [[ -z "${RAILWAY_TOKEN:-}" ]]; then
        log_error "RAILWAY_TOKEN not set. Get token from Railway dashboard: https://dashboard.railway.app/settings/api-keys"
        exit 1
    fi

    # Check GitHub authentication for GHCR
    if [[ -z "${GITHUB_TOKEN:-}" ]]; then
        log_warn "GITHUB_TOKEN not set. Required for GHCR authentication."
        log_warn "Get token from: https://github.com/settings/tokens"
    else
        log_info "GitHub token available for GHCR access"
    fi

    log_info "Railway CLI authenticated"
}

# Validate environment
validate_environment() {
    if [[ -z "${PROJECT_ID:-}" ]]; then
        log_error "RAILWAY_PROJECT_ID not set. Find it at: https://dashboard.railway.app/admin/projects"
        exit 1
    fi

    log_info "Validating Railway project: ${PROJECT_ID}"

    railway project get --id "${PROJECT_ID}" >/dev/null 2>&1 || {
        log_error "Project ${PROJECT_ID} not found"
        exit 1
    }
}

# Login to GitHub Container Registry
login_to_ghcr() {
    log_info "Authenticating to GitHub Container Registry..."

    if [[ -n "${GITHUB_TOKEN:-}" ]]; then
        echo "${GITHUB_TOKEN}" | docker login "${GHCR_REGISTRY}" -u "${GHCR_OWNER}" --password-stdin
        log_info "Successfully authenticated to GHCR"
    else
        log_warn "GITHUB_TOKEN not set - using build from local Dockerfile"
    fi
}

# Pull sport-specific model image from GHCR
pull_model_image() {
    local image_name="$1"
    local tag="$2"

    log_info "Pulling model image: ${GHCR_REGISTRY}/${image_name}:${tag}"

    docker pull "${GHCR_REGISTRY}/${image_name}:${tag}" 2>/dev/null || {
        log_warn "Could not pull ${image_name}:${tag} - may not exist in registry"
        return 1
    }
}

# Deploy to Railway
deploy_to_railway() {
    local environment="${1:-production}"

    log_info "Deploying to ${environment} on Railway..."

    pushd "$(dirname "$0")/../.." >/dev/null

    # Set environment variables via Railway
    railway env set APP_ENV "${environment}" --project "${PROJECT_ID}"

    # Login to GHCR for image pulls if needed
    login_to_ghcr

    # Deploy the project
    railway up --project "${PROJECT_ID}" --detach

    popd >/dev/null

    log_info "Deployment initiated"
}

# Health check
health_check() {
    local url="${RAILWAY_SERVICE_URL:-https://api.railway.app/ping}"
    local max_attempts=30
    local attempt=1

    log_info "Waiting for health check..."

    # Get service URL dynamically if not set
    if [[ "${RAILWAY_SERVICE_URL:-}" == "https://api.railway.app/ping" ]]; then
        RAILWAY_SERVICE_URL=$(railway service list --project "${PROJECT_ID}" --json 2>/dev/null | jq -r '.[] | select(.name=="backend") | .url' 2>/dev/null || echo "")
    fi

    if [[ -z "${RAILWAY_SERVICE_URL:-}" || "${RAILWAY_SERVICE_URL}" == "" ]]; then
        log_warn "Could not determine service URL, skipping health check verification"
        return 0
    fi

    while [[ ${attempt} -le ${max_attempts} ]]; do
        if curl -sf "${RAILWAY_SERVICE_URL}/health" >/dev/null 2>&1; then
            log_info "Health check passed!"
            return 0
        fi

        log_warn "Attempt ${attempt}/${max_attempts} - waiting..."
        sleep 10
        ((attempt++))
    done

    log_error "Health check failed after ${max_attempts} attempts"
    return 1
}

# Rollback to previous deployment
rollback() {
    local deployment_id="${1:-}"

    log_warn "Rolling back deployment..."

    if [[ -n "${deployment_id:-}" ]]; then
        railway deployments promote --id "${deployment_id}" --project "${PROJECT_ID}"
    else
        # Get previous stable deployment
        railway deployments list --project "${PROJECT_ID}" --json | \
            jq -r '.[0].id' > /tmp/prev_deployment 2>/dev/null || {
            log_error "Failed to get previous deployment"
            exit 1
        }
        local prev_deployment=$(cat /tmp/prev_deployment)
        railway deployments promote --id "${prev_deployment}" --project "${PROJECT_ID}"
    fi

    log_info "Rollback complete. Verifying health..."
    health_check
}

# Get deployment status
status() {
    railway deployments list --project "${PROJECT_ID}" -n 10
    railway service list --project "${PROJECT_ID}"
    railway logs --project "${PROJECT_ID}" --tail --lines 100
}

# Show environment variables
env_show() {
    railway env list --project "${PROJECT_ID}"
}

# Deploy sport-specific model
deploy_sport_model() {
    local sport="$1"
    local variant="$2"
    local version="$3"
    local image_tag="${sport}-${variant}-${version}"

    log_info "Deploying sport-specific model: ${image_tag}"

    pushd "$(dirname "$0")/../.." >/dev/null

    # Login to GHCR
    login_to_ghcr

    # Pull the sport-specific image
    pull_model_image "aiodds/${sport}" "${variant}" 2>/dev/null || {
        log_warn "Sport model image not found. CI/CD pipeline should build these."
    }

    # Set sport-specific environment
    railway env set MODEL_SPORT "${sport}" --project "${PROJECT_ID}"

    # Deploy
    railway up --project "${PROJECT_ID}" --detach

    popd >/dev/null

    log_info "Sport model deployment initiated: ${image_tag}"
}

# Usage
usage() {
    cat << EOF
Usage: $(basename "$0") <command> [options]

Commands:
    deploy <environment>          Deploy to specified environment (staging/production)
    deploy-sport <sport> <variant> <version>  Deploy sport-specific model image
    rollback [deployment]         Roll back to specified deployment ID or previous
    status                        Show deployment status
    health                        Check health endpoint
    env                           Show environment variables
    help                          Show this help

Environment variables:
    RAILWAY_PROJECT_ID            Railway project ID (required)
    RAILWAY_SERVICE_NAME          Service name (default: backend)
    RAILWAY_ENV                   Deployment environment (default: production)
    RAILWAY_TOKEN                 Railway API token (required)
    RAILWAY_SERVICE_URL           Service URL for health checks
    RAILWAY_IMAGE_TAG             Image tag to deploy (default: latest)
    GITHUB_TOKEN                  GitHub token for GHCR authentication (required for sport models)
    GHCR_REGISTRY                 GitHub Container Registry URL (default: ghcr.io)
    GHCR_OWNER                    GHCR owner/organization (default: aiodds)

Sport Image Tags:
    backend:latest                  Latest stable build
    backend:${{ github.sha }}       Specific commit build

    basketball-baseline-logistic-v1 Basketball model
    cricket-baseline-logistic-v1    Cricket model
    volleyball-baseline-logistic-v1 Volleyball model

Container Image Reference Format:
    ghcr.io/{owner}/aiodds:{tag}

Examples:
    RAILWAY_PROJECT_ID=abc123 ./deploy/railway.sh deploy staging
    ./deploy/railway.sh rollback
    ./deploy/railway.sh env
    GITHUB_TOKEN=ghp_xxx ./deploy/railway.sh deploy-sport basketball baseline-logistic v1
EOF
}

# Main
main() {
    local command="${1:-help}"

    case "${command}" in
        deploy)
            check_prerequisites
            validate_environment
            deploy_to_railway "${2:-production}"
            health_check
            ;;
        deploy-sport)
            check_prerequisites
            validate_environment
            deploy_sport_model "${2:-}" "${3:-}" "${4:-}"
            health_check
            ;;
        rollback)
            check_prerequisites
            rollback "${2:-}"
            ;;
        status)
            check_prerequisites
            validate_environment
            status
            ;;
        health)
            health_check
            ;;
        env)
            check_prerequisites
            validate_environment
            env_show
            ;;
        help|--help|-h)
            usage
            ;;
        *)
            log_error "Unknown command: ${command}"
            usage
            exit 1
            ;;
    esac
}

main "$@"