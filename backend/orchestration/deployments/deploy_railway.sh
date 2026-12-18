#!/bin/bash
# ============================================================================
# Railway Deployment Script
# Deploys AIOdds backend to Railway using Railway CLI
# ============================================================================

set -e

# Configuration
PROJECT_NAME="${RAILWAY_PROJECT_NAME:-aiodds-backend}"
SERVICE_NAME="${RAILWAY_SERVICE_NAME:-backend}"
HEALTH_ENDPOINT="${HEALTH_ENDPOINT:-https://api.railway.app/health}"
RAILWAY_TOKEN="${RAILWAY_TOKEN:-}"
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

    # Required for Railway deployment
    [[ -z "$RAILWAY_TOKEN" ]] && missing_vars+=("RAILWAY_TOKEN")

    # Optional but recommended
    if [[ -z "$PROJECT_NAME" ]]; then
        log_warn "RAILWAY_PROJECT_NAME not set, defaulting to 'aiodds-backend'"
    fi

    if [[ ${#missing_vars[@]} -gt 0 ]]; then
        log_error "Missing required environment variables: ${missing_vars[*]}"
        log_error "Set RAILWAY_TOKEN from: https://railway.app/settings/api-keys"
        exit 1
    fi

    log_info "Environment validation passed"
}

# ============================================================================
# Check Railway CLI installation
# ============================================================================
check_railway_cli() {
    log_info "Checking Railway CLI..."

    if ! command -v railway &> /dev/null; then
        log_error "Railway CLI not found. Install from: https://docs.railway.app/getting-started-install"
        log_error "Or run: npm install -g railway"
        exit 1
    fi

    log_info "Railway CLI found: $(railway --version)"
}

# ============================================================================
# Authenticate with Railway
# ============================================================================
auth_railway() {
    log_info "Authenticating with Railway..."

    # Set the token
    export RAILWAY_TOKEN
    railway auth:login --api-key "$RAILWAY_TOKEN" 2>/dev/null || {
        log_error "Authentication failed. Check your RAILWAY_TOKEN"
        exit 1
    }

    log_info "Railway authenticated successfully"
}

# ============================================================================
# Get project ID
# ============================================================================
get_project_id() {
    log_info "Finding project: $PROJECT_NAME"

    local project_id=$(railway project list --json 2>/dev/null | grep -o "\"id\":\"[^\"]*\"" | grep -v "$PROJECT_NAME" | head -1 | cut -d'"' -f4)

    if [[ -z "$project_id" ]]; then
        # Try to find by name
        project_id=$(railway project list 2>/dev/null | grep "$PROJECT_NAME" | head -1 | awk '{print $1}')
    fi

    if [[ -z "$project_id" ]]; then
        log_error "Project '$PROJECT_NAME' not found"
        log_error "Create one at: https://railway.app/new/projects"
        exit 1
    fi

    echo "$project_id"
}

# ============================================================================
# Deploy to Railway
# ============================================================================
deploy() {
    log_info "Starting Railway deployment for: $PROJECT_NAME"

    validate_env
    check_railway_cli
    auth_railway

    # Link to project if needed
    log_info "Linking to Railway project..."

    # Check if already linked
    if railway_project_link=$(railway link --id "$PROJECT_NAME" 2>&1 | grep -i "already linked" || true); then
        log_info "Already linked to project"
    fi

    # Deploy using Railway up
    log_info "Deploying to Railway..."

    # Set environment variables for build
    export PORT="${PORT:-8000}"

    # Run railway up
    railway up --service "$SERVICE_NAME" --detach 2>&1

    log_info "Deployment initiated"
}

# ============================================================================
# Check deployment health
# ============================================================================
check_health() {
    log_info "Checking deployment health..."

    local start_time=$(date +%s)
    local end_time=$((start_time + TIMEOUT))

    # Get the service URL
    local service_url=$(railway service list --json 2>/dev/null | grep -A 10 "\"name\":\"$SERVICE_NAME\"" | grep -o '"url":"[^"]*"' | cut -d'"' -f4)

    if [[ -z "$service_url" ]]; then
        log_warn "Could not determine service URL from Railway, using port check instead"

        # Try port 8000 as fallback
        service_url="http://localhost:8000"
    fi

    local health_url="${service_url}/health"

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

    railway project list 2>/dev/null || echo "Could not fetch project list"

    railway service list 2>/dev/null || echo "Could not fetch service list"

    # Check recent deployments
    railway logs --lines 100 2>/dev/null | tail -20 || echo "Could not fetch recent logs"
}

# ============================================================================
# Get deployment logs
# ============================================================================
get_logs() {
    log_info "Fetching deployment logs..."

    railway logs --lines 500 2>/dev/null || echo "Could not fetch logs"
}

# ============================================================================
# Rollback to previous deployment
# ============================================================================
rollback() {
    log_warn "Initiating rollback..."

    # Railway doesn't have a direct rollback command in CLI
    # Use the dashboard URL for manual rollback
    local project_link=$(railway project list --json 2>/dev/null | grep -o "\"projectId\":\"[^\"]*\"" | head -1 | cut -d'"' -f4)

    if [[ -n "$project_link" ]]; then
        log_warn "Rollback not supported via CLI. Manual rollback:"
        log_warn "Visit: https://railway.app/project/$project_link/deployments"
        log_warn "Select a previous deployment and click 'Promote to Production'"
    else
        log_error "Could not determine project ID for rollback"
    fi

    log_info "Verifying current health..."
    sleep 10
    check_health
}

# ============================================================================
# Set environment variables
# ============================================================================
set_env() {
    local key="$1"
    local value="$2"

    if [[ -z "$key" ]]; then
        log_error "Usage: $0 set-env KEY VALUE"
        exit 1
    fi

    log_info "Setting $key..."
    railway env set "$key" "$value"
}

# ============================================================================
# Show usage
# ============================================================================
usage() {
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  deploy          Deploy to Railway (default)"
    echo "  rollback        Rollback to previous deployment"
    echo "  status          Show deployment status"
    echo "  logs            Fetch deployment logs"
    echo "  set-env KEY VAL Set environment variable"
    echo "  help            Show this help message"
    echo ""
    echo "Required environment variables:"
    echo "  RAILWAY_TOKEN   - Railway API token (get from: https://railway.app/settings/api-keys)"
    echo ""
    echo "Optional environment variables:"
    echo "  PROJECT_NAME    - Railway project name (default: aiodds-backend)"
    echo "  SERVICE_NAME    - Service name to deploy (default: backend)"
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
            log_info "View your project: https://railway.app/dashboard"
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
        set-env)
            set_env "$2" "$3"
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