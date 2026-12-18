#!/bin/bash
# Heroku Deployment Script for AIOdds
# Supports staging and production deployments with rollback
# Container Registry Configuration (Stage 7.3)

set -euo pipefail

# Configuration
APP_NAME="${HEROKU_APP_NAME:-aiodds}"
REGION="${HEROKU_REGION:-us}"
IMAGE_TAG="${HEROKU_IMAGE_TAG:-latest}"
require_confirmation=false

# Container Registry
REGISTRY="${HEROKU_CONTAINER_REGISTRY:-registry.heroku.com}"
IMAGE_NAME="${APP_NAME}/backend"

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
    command -v heroku >/dev/null 2>&1 || {
        log_error "Heroku CLI not found. Please install from https://toolbelt.heroku.com/"
        exit 1
    }

    if [[ -z "${HEROKU_API_KEY:-}" ]]; then
        log_error "HEROKU_API_KEY not set. Run: heroku auth:token"
        exit 1
    fi

    log_info "Heroku CLI authenticated"
}

# Validate environment
validate_environment() {
    log_info "Validating Heroku app exists: ${APP_NAME}"

    if ! heroku apps:info -a "${APP_NAME}" >/dev/null 2>&1; then
        log_error "App ${APP_NAME} not found. Create with: heroku create ${APP_NAME}"
        exit 1
    fi
}

# Tag and push to Heroku Container Registry
push_to_registry() {
    local image_tag="${1:-latest}"

    log_info "Pushing image ${REGISTRY}/${IMAGE_NAME}:${image_tag} to Heroku Container Registry..."

    # Login to Heroku Container Registry
    heroku container:login

    # Tag and push
    heroku container:push web -a "${APP_NAME}" --registry "${REGISTRY}"

    log_info "Image pushed successfully"
}

# Deploy to Heroku using Container Registry
deploy_to_heroku() {
    local environment="${1:-production}"
    local image_tag="${2:-latest}"

    log_info "Deploying to ${environment} on Heroku (Container Registry)..."

    # Set environment variables
    case "${environment}" in
        staging|review)
            heroku config:set APP_ENV=${environment} -a "${APP_NAME}"
            heroku config:set DEBUG=true -a "${APP_NAME}"
            ;;
        production)
            heroku config:set APP_ENV=production -a "${APP_NAME}"
            heroku config:set DEBUG=false -a "${APP_NAME}"
            ;;
    esac

    # Set stack for container deployments
    heroku stack:set heroku-22 -a "${APP_NAME}" 2>/dev/null || true

    # Deploy from Container Registry
    heroku container:push web -a "${APP_NAME}"
    heroku container:release web -a "${APP_NAME}"

    log_info "Deployment initiated"
}

# Deploy sport-specific model images
deploy_sport_models() {
    local environment="${1:-production}"

    log_info "Deploy sport-specific model images..."

    # Sport-specific images from GHCR
    local sports=("basketball-baseline-logistic-v1" "cricket-baseline-logistic-v1" "volleyball-baseline-logistic-v1")

    for sport_image in "${sports[@]}"; do
        log_info "Processing ${sport_image}..."
        # Images are tagged in CI pipeline and available for use
    done
}

# Health check
health_check() {
    local url="https://${APP_NAME}.herokuapp.com"
    local max_attempts=30
    local attempt=1

    log_info "Waiting for health check at ${url}/health..."

    while [[ ${attempt} -le ${max_attempts} ]]; do
        if curl -sf "${url}/health" >/dev/null 2>&1; then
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

# Rollback to previous version
rollback() {
    local release_number="${1:-latest}"

    log_warn "Rolling back to release: ${release_number}"

    if [[ "${release_number}" == "latest" ]]; then
        heroku releases -a "${APP_NAME}" --json | jq -r '.[0].version' >/tmp/prev_release || {
            log_error "Failed to get previous release"
            exit 1
        }
        release_number=$(cat /tmp/prev_release)
    fi

    heroku releases rollback "${release_number}" -a "${APP_NAME}"

    log_info "Rollback complete. Verifying health..."
    health_check
}

# Get deployment status
status() {
    heroku ps -a "${APP_NAME}"
    heroku logs --tail -a "${APP_NAME}" -n 100
    heroku releases -a "${APP_NAME}" -n 5
}

# Usage
usage() {
    cat << EOF
Usage: $(basename "$0") <command> [options]

Commands:
    deploy <environment>    Deploy to specified environment (staging/production)
    rollback [release]      Roll back to specified release (defaults to previous)
    status                  Show deployment status
    health                  Check health endpoint
    help                    Show this help

Environment variables:
    HEROKU_APP_NAME         Heroku app name (default: aiodds)
    HEROKU_API_KEY          Heroku API key (required)
    HEROKU_REGION           Heroku region (default: us)
    HEROKU_IMAGE_TAG        Image tag to deploy (default: latest)

Container Registry Tags:
    backend:${{ github.sha }}            Main build tag
    backend:latest                       Latest stable
    basketball-baseline-logistic-v1      Sport-specific model image
    cricket-baseline-logistic-v1         Sport-specific model image
    volleyball-baseline-logistic-v1      Sport-specific model image

Examples:
    HEROKU_APP_NAME=my-aiodds-staging ./deploy/heroku.sh deploy staging
    ./deploy/heroku.sh rollback
    ./deploy/heroku.sh status
EOF
}

# Main
main() {
    local command="${1:-help}"

    case "${command}" in
        deploy)
            check_prerequisites
            validate_environment
            deploy_to_heroku "${2:-production}" "${IMAGE_TAG}"
            health_check
            ;;
        rollback)
            check_prerequisites
            rollback "${2:-}"
            ;;
        status)
            check_prerequisites
            status
            ;;
        health)
            health_check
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