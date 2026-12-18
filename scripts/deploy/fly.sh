#!/bin/bash
# Fly.io Deployment Script for AIOdds
# Supports staging and production deployments with rollback
# Container Registry Configuration (Stage 7.3)

set -euo pipefail

# Configuration
APP_NAME="${FLY_APP_NAME:-aiodds}"
REGION="${FLY_REGION:-fra}"
PROFILE="${FLY_PROFILE:-production}"
IMAGE_TAG="${FLY_IMAGE_TAG:-latest}"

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
    command -v flyctl >/dev/null 2>&1 || {
        log_error "Fly.io CLI not found. Please install from https://fly.io/docs/flyctl/install/"
        log_info "Install with: curl -L https://fly.io/install.sh | sh"
        exit 1
    }

    if [[ -z "${FLY_API_TOKEN:-}" ]]; then
        log_error "FLY_API_TOKEN not set. Get token from: https://fly.io/user/personal_access_tokens"
        exit 1
    fi

    # Check GitHub authentication for GHCR
    if [[ -z "${GITHUB_TOKEN:-}" ]]; then
        log_warn "GITHUB_TOKEN not set. Required for GHCR authentication."
        log_warn "Get token from: https://github.com/settings/tokens"
    else
        log_info "GitHub token available for GHCR access"
    fi

    log_info "Fly.io CLI authenticated"
}

# Validate environment
validate_environment() {
    log_info "Validating Fly.io app: ${APP_NAME}"

    if ! flyctl status --app "${APP_NAME}" >/dev/null 2>&1; then
        log_error "App ${APP_NAME} not found. Create with: flyctl apps create ${APP_NAME}"
        exit 1
    fi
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

# Deploy to Fly.io
deploy_to_fly() {
    local environment="${1:-production}"
    local image_tag="${2:-latest}"

    log_info "Deploying to ${environment} on Fly.io..."

    pushd "$(dirname "$0")/../.." >/dev/null

    # Set secrets
    flyctl secrets set APP_ENV="${environment}" --app "${APP_NAME}"

    # Login to GHCR for image pulls if needed
    login_to_ghcr

    # Deploy using fly.toml configuration
    if [[ "${environment}" == "staging" ]]; then
        flyctl deploy --app "${APP_NAME}" --region "${REGION}" --wait-time 60s
    else
        flyctl deploy --app "${APP_NAME}" --region "${REGION}" --wait-time 60s
    fi

    popd >/dev/null

    log_info "Deployment initiated"
}

# Health check
health_check() {
    local url="https://${APP_NAME}.${REGION}.fly.dev"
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
        # Get previous stable release
        flyctl releases list --app "${APP_NAME}" --json | \
            jq -r '.[1].id' > /tmp/prev_release 2>/dev/null || {
            log_error "Failed to get previous release"
            exit 1
        }
        local prev_release=$(cat /tmp/prev_release)
        flyctl release undo --app "${APP_NAME}" --release-id "${prev_release}"
    else
        flyctl release revert --app "${APP_NAME}" --release-id "${release_number}"
    fi

    log_info "Rollback complete. Verifying health..."
    health_check
}

# Scale application
scale() {
    local count="${1:-1}"

    log_info "Scaling to ${count} instances..."
    flyctl scale count "${count}" --app "${APP_NAME}"
}

# Get deployment status
status() {
    flyctl status --app "${APP_NAME}"
    flyctl logs --app "${APP_NAME}" --tail --lines 100
    flyctl releases list --app "${APP_NAME}" -n 10
}

# Show secrets
secrets_show() {
    flyctl secrets list --app "${APP_NAME}"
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
    flyctl secrets set MODEL_SPORT="${sport}" --app "${APP_NAME}"

    # Deploy
    flyctl deploy --app "${APP_NAME}" --region "${REGION}"

    popd >/dev/null

    log_info "Sport model deployment initiated: ${image_tag}"
}

# Usage
usage() {
    cat << EOF
Usage: $(basename "$0") <command> [options]

Commands:
    deploy <environment>    Deploy to specified environment (staging/production)
    deploy-sport <sport> <variant> <version>  Deploy sport-specific model image
    rollback [release]      Roll back to specified release or previous
    scale <count>           Scale to specified number of instances
    status                  Show deployment status
    health                  Check health endpoint
    secrets                 Show application secrets
    help                    Show this help

Environment variables:
    FLY_APP_NAME            Fly.io application name (default: aiodds)
    FLY_REGION              Deployment region (default: fra)
    FLY_API_TOKEN           Fly.io API token (required)
    FLY_PROFILE             Fly.io profile (production/staging)
    FLY_IMAGE_TAG           Image tag to deploy (default: latest)
    GITHUB_TOKEN            GitHub token for GHCR authentication (required for sport models)
    GHCR_REGISTRY           GitHub Container Registry URL (default: ghcr.io)
    GHCR_OWNER              GHCR owner/organization (default: aiodds)

Sport Image Tags:
    backend:latest                  Latest stable build
    backend:${{ github.sha }}       Specific commit build

    basketball-baseline-logistic-v1 Basketball model
    cricket-baseline-logistic-v1    Cricket model
    volleyball-baseline-logistic-v1 Volleyball model

Container Image Reference Format:
    ghcr.io/{owner}/aiodds:{tag}

Examples:
    FLY_APP_NAME=my-aiodds-staging ./deploy/fly.sh deploy staging
    ./deploy/fly.sh rollback
    ./deploy/fly.sh scale 3
    GITHUB_TOKEN=ghp_xxx ./deploy/fly.sh deploy-sport basketball baseline-logistic v1
EOF
}

# Main
main() {
    local command="${1:-help}"

    case "${command}" in
        deploy)
            check_prerequisites
            validate_environment
            deploy_to_fly "${2:-production}" "${IMAGE_TAG}"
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
            validate_environment
            rollback "${2:-}"
            ;;
        scale)
            check_prerequisites
            scale "${2:-1}"
            ;;
        status)
            check_prerequisites
            validate_environment
            status
            ;;
        health)
            health_check
            ;;
        secrets)
            check_prerequisites
            validate_environment
            secrets_show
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