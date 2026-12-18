#!/bin/bash
# Heroku Deployment Script for AIOdds
# Supports staging and production deployments with rollback

set -euo pipefail

# Configuration
APP_NAME="${HEROKU_APP_NAME:-aiodds}"
REGION="${HEROKU_REGION:-us}"
require_confirmation=false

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

# Deploy to Heroku
deploy_to_heroku() {
    local environment="${1:-production}"

    log_info "Deploying to ${environment} on Heroku..."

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

    # Deploy using Deckfile
    heroku stack:set heroku-22 -a "${APP_NAME}" 2>/dev/null || true

    # Heroku container release
    heroku container:push web -a "${APP_NAME}"
    heroku container:release web -a "${APP_NAME}"

    log_info "Deployment initiated"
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
            deploy_to_heroku "${2:-production}"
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