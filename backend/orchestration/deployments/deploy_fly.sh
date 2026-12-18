#!/bin/bash
# ============================================================================
# Fly.io Deployment Script
# Deploys AIOdds backend to Fly.io using flyctl
# ============================================================================

set -e

# Configuration
APP_NAME="${FLY_APP_NAME:-aiodds-backend}"
REGION="${REGION:-iad}"  # Default to US East
HEALTH_ENDPOINT="${HEALTH_ENDPOINT:-https://${APP_NAME}.fly.dev/health}"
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

    # Required for Fly.io deployment
    # FLY_API_TOKEN is required for most operations
    if [[ -z "$FLY_API_TOKEN" ]]; then
        # Check if flyctl can use internal auth
        if ! flyctl auth status &> /dev/null; then
            missing_vars+=("FLY_API_TOKEN")
        fi
    fi

    if [[ ${#missing_vars[@]} -gt 0 ]]; then
        log_error "Missing required environment variables: ${missing_vars[*]}"
        log_error "Set FLY_API_TOKEN or login via: flyctl auth login"
        exit 1
    fi

    if [[ -z "$APP_NAME" ]]; then
        log_error "FLY_APP_NAME must be set"
        exit 1
    fi

    log_info "Environment validation passed"
}

# ============================================================================
# Check flyctl installation
# ============================================================================
check_flyctl() {
    log_info "Checking Fly.io CLI..."

    if ! command -v flyctl &> /dev/null; then
        log_error "flyctl not found. Install from: https://fly.io/docs/hands-on/install-flyctl/"
        log_error "Or run: curl -L https://fly.io/install.sh | sh"
        exit 1
    fi

    local version=$(flyctl --version 2>/dev/null || echo "unknown")
    log_info "flyctl found: $version"
}

# ============================================================================
# Check authentication
# ============================================================================
auth_fly() {
    log_info "Checking Fly.io authentication..."

    if ! flyctl auth status &> /dev/null; then
        log_error "Not authenticated with Fly.io"
        log_error "Run: flyctl auth login"
        exit 1
    fi

    local user=$(flyctl auth status 2>/dev/null | grep "user:" | awk '{print $2}' || echo "authenticated")
    log_info "Authenticated as: $user"
}

# ============================================================================
# Check if app exists, create if not
# ============================================================================
ensure_app() {
    log_info "Ensuring app exists: $APP_NAME"

    if flyctl apps list 2>/dev/null | grep -q "^$APP_NAME "; then
        log_info "App $APP_NAME already exists"
    else
        log_info "Creating new app: $APP_NAME in region $REGION"
        flyctl apps create "$APP_NAME" --region "$REGION"
    fi
}

# ============================================================================
# Deploy to Fly.io
# ============================================================================
deploy() {
    log_info "Starting Fly.io deployment for: $APP_NAME"

    validate_env
    check_flyctl
    auth_fly
    ensure_app

    log_info "Deploying to Fly.io..."

    # Fly deploy with release command
    flyctl deploy --app "$APP_NAME" --detach 2>&1

    log_info "Deployment initiated"
}

# ============================================================================
# Check deployment health
# ============================================================================
check_health() {
    log_info "Checking deployment health..."

    local start_time=$(date +%s)
    local end_time=$((start_time + TIMEOUT))

    # Wait for deployments to complete
    log_info "Waiting for deployment to stabilize..."

    while true; do
        local current_time=$(date +%s)

        if [[ $current_time -ge $end_time ]]; then
            log_error "Health check timed out after ${TIMEOUT}s"
            return 1
        fi

        # Check if app is deployed and healthy
        local status=$(flyctl status --app "$APP_NAME" 2>/dev/null | grep "Status:" | awk '{print $2}' || echo "unhealthy")

        if [[ "$status" == "running" ]] || [[ "$status" == "active" ]]; then
            break
        fi

        log_info "Waiting for app to become running... ($((current_time - start_time))s elapsed) Current status: $status"
        sleep 5
    done

    # Try health endpoint
    local app_url=$(flyctl apps show "$APP_NAME" 2>/dev/null | grep "Hostname" | awk '{print $3}' || echo "")

    if [[ -z "$app_url" ]]; then
        app_url="${APP_NAME}.fly.dev"
    fi

    local health_url="https://${app_url}/health"

    log_info "Health check URL: $health_url"

    while true; do
        local current_time=$(date +%s)

        if [[ $current_time -ge $end_time ]]; then
            log_error "Health check timed out after ${TIMEOUT}s"
            return 1
        fi

        # Try to hit the health endpoint
        if curl -sf --max-time 10 "$health_url" > /dev/null 2>&1; then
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

    flyctl status --app "$APP_NAME" 2>/dev/null || echo "Could not fetch status"

    flyctl logs --app "$APP_NAME" --lines 100 2>/dev/null | tail -20 || echo "Could not fetch recent logs"
}

# ============================================================================
# Get deployment logs
# ============================================================================
get_logs() {
    log_info "Fetching deployment logs..."

    flyctl logs --app "$APP_NAME" --lines 500 2>/dev/null || echo "Could not fetch logs"
}

# ============================================================================
# Rollback to previous release
# ============================================================================
rollback() {
    log_warn "Initiating rollback..."

    # List releases and get the previous one
    local releases=$(flyctl releases list --app "$APP_NAME" 2>/dev/null | tail -n +2 | head -2 | tail -1)

    if [[ -z "$releases" ]]; then
        log_error "No previous releases found for rollback"
        return 1
    fi

    local release_version=$(echo "$releases" | awk '{print $1}')

    log_info "Rolling back to release: $release_version"

    flyctl releases rollback "$release_version" --app "$APP_NAME"

    log_info "Rollback complete. Verifying health..."
    sleep 10
    check_health
}

# ============================================================================
# Scale instances
# ============================================================================
scale() {
    local count="${1:-1}"

    log_info "Scaling to $count instance(s)..."

    flyctl scale count --app "$APP_NAME" "$count"
}

# ============================================================================
# Set secrets
# ============================================================================
set_secret() {
    local key="$1"
    local value="$2"

    if [[ -z "$key" ]]; then
        log_error "Usage: $0 set-secret KEY VALUE"
        exit 1
    fi

    log_info "Setting secret $key..."
    flyctl secrets set "$key=$value" --app "$APP_NAME"
}

# ============================================================================
# Show usage
# ============================================================================
usage() {
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  deploy          Deploy to Fly.io (default)"
    echo "  rollback        Rollback to previous release"
    echo "  status          Show deployment status"
    echo "  logs            Fetch deployment logs"
    echo "  scale N         Scale to N instances"
    echo "  set-secret KV   Set a secret value"
    echo "  help            Show this help message"
    echo ""
    echo "Required environment variables:"
    echo "  FLY_API_TOKEN   - Fly.io API token (or authenticate via CLI)"
    echo ""
    echo "Optional environment variables:"
    echo "  FLY_APP_NAME    - Fly.io app name (default: aiodds-backend)"
    echo "  REGION          - Region for new apps (default: iad)"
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
            log_info "Deployment successful!"
            log_info "App URL: https://${APP_NAME}.fly.dev"
            ;;
        rollback)
            rollback
            ;;
        status)
            get_status
            ;;
        logs)
            get_logs
            ;;
        scale)
            scale "$2"
            ;;
        set-secret)
            set_secret "$2" "$3"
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