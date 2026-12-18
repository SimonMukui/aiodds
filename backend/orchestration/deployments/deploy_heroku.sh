#!/bin/bash
# ============================================================================
# Heroku Deployment Script
# Deploys AIOdds backend to Heroku using Docker buildpack
# ============================================================================

set -e

# Configuration
APP_NAME="${HEROKU_APP_NAME:-aiodds-backend}"
REGISTRY_IMAGE="registry.heroku.com/${APP_NAME}/web"
HEALTH_ENDPOINT="${HEALTH_ENDPOINT:-https://${APP_NAME}.herokuapp.com/health}"
TIMEOUT="${DEPLOY_TIMEOUT:-300}"  # 5 minutes

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# ============================================================================
# Validate environment variables
# ============================================================================
validate_env() {
    log_info "Validating environment variables..."

    local missing_vars=()

    # Required for Heroku deployment
    [[ -z "$HEROKU_API_KEY" ]] && missing_vars+=("HEROKU_API_KEY")
    [[ -z "$HEROKU_EMAIL" ]] && missing_vars+=("HEROKU_EMAIL")
    [[ -z "$HEROKU_TEAM_ID" ]] && missing_vars+=("HEROKU_TEAM_ID")

    # Optional but recommended
    if [[ -z "$APP_NAME" ]]; then
        log_warn "HEROKU_APP_NAME not set, defaulting to 'aiodds-backend'"
    fi

    if [[ ${#missing_vars[@]} -gt 0 ]]; then
        log_error "Missing required environment variables: ${missing_vars[*]}"
        log_error "Set them before running this script or use: export HEROKU_API_KEY=your_key"
        exit 1
    fi

    log_info "Environment validation passed"
}

# ============================================================================
# Authenticate with Heroku Container Registry
# ============================================================================
auth_heroku() {
    log_info "Authenticating with Heroku Container Registry..."

    # Check if Heroku CLI is installed
    if ! command -v herokugc &> /dev/null && ! command -v heroku &> /dev/null; then
        log_error "Heroku CLI not found. Install from: https://devcenter.heroku.com/articles/heroku-cli"
        exit 1
    fi

    # Extract API key and login
    HEROKU_API_KEY_CLEAN=$(echo "$HEROKU_API_KEY" | tr -d '\r')

    # Login via CLI (preferred) or direct auth
    if command -v heroku &> /dev/null; then
        echo "$HEROKU_API_KEY_CLEAN" | heroku auth:token > /dev/null 2>&1 || true
        log_info "Heroku CLI authenticated"
    else
        # Fallback to container registry auth
        echo "$HEROKU_API_KEY_CLEAN" | docker login --username=_ --password-stdin registry.heroku.com
        log_info "Container registry authenticated"
    fi
}

# ============================================================================
# Build and push Docker image
# ============================================================================
build_and_push() {
    log_info "Building Docker image..."

    # Build the Docker image
    docker build -t "$REGISTRY_IMAGE" \
        --build-arg BUILD_DATE=$(date -u +%Y-%m-%dT%H:%M:%SZ) \
        -f Dockerfile . . 2>&1

    log_info "Pushing image to Heroku Container Registry..."
    docker push "$REGISTRY_IMAGE"
}

# ============================================================================
# Release the image to Heroku
# ============================================================================
release_image() {
    log_info "Releasing image to Heroku..."

    # Release the container
    heroku container:release web --app "$APP_NAME" --team "$HEROKU_TEAM_ID"

    log_info "Release command executed successfully"
}

# ============================================================================
# Check deployment health
# ============================================================================
check_health() {
    log_info "Checking deployment health..."

    local start_time=$(date +%s)
    local end_time=$((start_time + TIMEOUT))

    while true; do
        local current_time=$(date +%s)

        if [[ $current_time -ge $end_time ]]; then
            log_error "Health check timed out after ${TIMEOUT}s"
            return 1
        fi

        # Try to hit the health endpoint
        if curl -sf --max-time 10 "$HEALTH_ENDPOINT" > /dev/null 2>&1; then
            log_info "Health check passed! Application is ready."
            return 0
        fi

        log_info "Waiting for application to be ready... ($((current_time - start_time))s elapsed)"
        sleep 5
    done
}

# ============================================================================
# Get deployment status
# ============================================================================
get_status() {
    log_info "Fetching deployment status..."

    heroku ps --app "$APP_NAME" --team "$HEROKU_TEAM_ID" 2>/dev/null || echo "Could not fetch dyno status"

    heroku logs --tail --num 100 --app "$APP_NAME" --team "$HEROKU_TEAM_ID" 2>/dev/null | tail -20 || echo "Could not fetch recent logs"
}

# ============================================================================
# Rollback to previous release
# ============================================================================
rollback() {
    log_warn "Initiating rollback..."

    # Get the previous release
    local prev_release=$(heroku releases --app "$APP_NAME" --team "$HEROKU_TEAM_ID" -l | tail -n +2 | head -2 | tail -1 | awk '{print $1}')

    if [[ -z "$prev_release" ]]; then
        log_error "No previous release found for rollback"
        return 1
    fi

    log_info "Rolling back to release: $prev_release"

    heroku rollback "$prev_release" --app "$APP_NAME" --team "$HEROKU_TEAM_ID"

    log_info "Rollback complete. Verifying health..."
    sleep 10
    check_health
}

# ============================================================================
# Main deployment function
# ============================================================================
deploy() {
    log_info "Starting Heroku deployment for: $APP_NAME"

    validate_env
    auth_heroku
    build_and_push
    release_image

    log_info "Deployment initiated. Waiting for health check..."
    if check_health; then
        log_info "Deployment successful!"
        get_status
        log_info "App URL: https://${APP_NAME}.herokuapp.com"
    else
        log_error "Deployment completed but health check failed"
        get_status
        exit 1
    fi
}

# ============================================================================
# Show usage
# ============================================================================
usage() {
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  deploy    Deploy to Heroku (default)"
    echo "  rollback  Rollback to previous release"
    echo "  status    Show deployment status"
    echo "  help      Show this help message"
    echo ""
    echo "Required environment variables:"
    echo "  HEROKU_API_KEY  - Heroku API key"
    echo "  HEROKU_EMAIL    - Heroku account email"
    echo "  HEROKU_TEAM_ID  - Heroku team ID"
    echo ""
    echo "Optional environment variables:"
    echo "  APP_NAME        - Heroku app name (default: aiodds-backend)"
    echo "  DEPLOY_TIMEOUT  - Health check timeout in seconds (default: 300)"
}

# ============================================================================
# Main entry point
# ============================================================================
main() {
    local command="${1:-deploy}"

    case "$command" in
        deploy)
            deploy
            ;;
        rollback)
            rollback
            ;;
        status)
            get_status
            ;;
        help|--help|-h)
            usage
            ;;
        *)
            log_error "Unknown command: $command"
            usage
            exit 1
            ;;
    esac
}

main "$@"