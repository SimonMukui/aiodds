#!/bin/bash
# Verification Script for AIOdds Deployment Pipeline
# Validates deployment pipeline configuration and environment parity

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

declare -a ERRORS=()
declare -a WARNINGS=()
PASS_COUNT=0

log_pass() {
    echo -e "${GREEN}[PASS]${NC} $1"
    PASS_COUNT=$((PASS_COUNT + 1))
}

log_error() {
    echo -e "${RED}[FAIL]${NC} $1"
    ERRORS+=("$1")
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
    WARNINGS+=("$1")
}

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

# Get project root (parent of scripts/deploy)
PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

# Check CI/CD workflow exists and has required jobs
check_ci_cd_workflow() {
    log_info "Checking CI/CD workflow..."

    local CI_CD_WORKFLOW="${PROJECT_ROOT}/.github/workflows/ci-cd.yml"

    if [[ -f "${CI_CD_WORKFLOW}" ]]; then
        log_pass "CI/CD workflow file exists"
    else
        log_error "CI/CD workflow file not found: ${CI_CD_WORKFLOW}"
        return 1
    fi

    # Check required jobs
    local required_jobs=("test" "build-validation" "build" "deployment-validation" "environment-validation")

    for job in "${required_jobs[@]}"; do
        if grep -q "^  ${job}:" "${CI_CD_WORKFLOW}" 2>/dev/null; then
            log_pass "CI/CD job '${job}' found"
        else
            log_warn "CI/CD job '${job}' not found (may be named differently)"
        fi
    done
}

# Check Dockerfile and multi-stage build
check_dockerfile() {
    log_info "Checking Dockerfile..."

    local DOCKERFILE="${PROJECT_ROOT}/backend/Dockerfile"

    if [[ -f "${DOCKERFILE}" ]]; then
        log_pass "Dockerfile exists"
    else
        log_error "Dockerfile not found: ${DOCKERFILE}"
        return 1
    fi

    # Check for multi-stage build
    if grep -q "FROM.*AS builder" "${DOCKERFILE}" 2>/dev/null; then
        log_pass "Multi-stage build (builder stage) found"
    else
        log_warn "Builder stage not found in Dockerfile"
    fi

    if grep -q "FROM.*AS model-serving" "${DOCKERFILE}" 2>/dev/null; then
        log_pass "Model-serving stage found"
    else
        log_warn "Model-serving stage not found in Dockerfile"
    fi

    # Check for healthcheck
    if grep -q "HEALTHCHECK" "${DOCKERFILE}" 2>/dev/null; then
        log_pass "Healthcheck defined"
    else
        log_warn "Healthcheck not defined in Dockerfile"
    fi
}

# Check model registry
check_model_registry() {
    log_info "Checking model registry..."

    local MODEL_REGISTRY="${PROJECT_ROOT}/backend/orchestration/model_registry.json"

    if [[ -f "${MODEL_REGISTRY}" ]]; then
        log_pass "Model registry file exists"
    else
        log_error "Model registry file not found: ${MODEL_REGISTRY}"
        return 1
    fi

    # Create a temporary Python script to check the registry
    # Using a temp file avoids shell escaping issues with single quotes in Python code
    local CHECK_SCRIPT
    CHECK_SCRIPT=$(mktemp --suffix=.py 2>/dev/null || echo "$TEMP_DIR/check_$$.py")

    cat > "${CHECK_SCRIPT}" << 'PYEOF'
import json
import sys

model_registry_path = sys.argv[1] if len(sys.argv) > 1 else "backend/orchestration/model_registry.json"

try:
    with open(model_registry_path) as f:
        r = json.load(f)

    model_count = len([k for k in r.keys() if ':' in k])
    artifact_count = len([v for v in r.values() if v.get('artifact_path')])
    checksum_count = len([v for v in r.values() if v.get('checksum')])

    print(f"{model_count},{artifact_count},{checksum_count}")
except Exception as e:
    print("0,0,0", file=sys.stderr)
    sys.exit(1)
PYEOF

    local result
    result=$(python "${CHECK_SCRIPT}" "${MODEL_REGISTRY}" 2>/dev/null) || result="0,0,0"

    # Clean up temp file
    rm -f "${CHECK_SCRIPT}" 2>/dev/null || true

    # Parse result
    IFS=',' read -r model_count artifact_count checksum_count <<< "${result}"

    if [[ ${model_count} -ge 3 ]]; then
        log_pass "Found ${model_count} registered models"
    else
        log_warn "Expected at least 3 model entries, found ${model_count}"
    fi

    if [[ ${artifact_count} -gt 0 ]]; then
        log_pass "${artifact_count} models have artifact paths"
    else
        log_warn "No models have artifact paths"
    fi

    if [[ ${checksum_count} -gt 0 ]]; then
        log_pass "${checksum_count} models have checksums"
    else
        log_warn "No models have checksums"
    fi
}

# Check deployment architecture
check_deployment_architecture() {
    log_info "Checking deployment architecture..."

    local DEPLOYMENT_ARCHITECTURE="${PROJECT_ROOT}/backend/orchestration/DEPLOYMENT_ARCHITECTURE.md"

    if [[ -f "${DEPLOYMENT_ARCHITECTURE}" ]]; then
        log_pass "Deployment architecture document exists"
    else
        log_error "Deployment architecture document not found"
        return 1
    fi

    # Check for required sections
    local sections=("Environment Parity" "Model Registry" "Container Registry" "Deployment Platform Profiles")

    for section in "${sections[@]}"; do
        if grep -q "${section}" "${DEPLOYMENT_ARCHITECTURE}" 2>/dev/null; then
            log_pass "Section '${section}' found in architecture document"
        else
            log_warn "Section '${section}' not found in architecture document"
        fi
    done
}

# Check deployment scripts
check_deployment_scripts() {
    log_info "Checking deployment scripts..."

    local scripts=("heroku.sh" "railway.sh" "fly.sh")

    for script in "${scripts[@]}"; do
        local script_path="${PROJECT_ROOT}/scripts/deploy/${script}"
        if [[ -f "${script_path}" ]]; then
            log_pass "Deployment script '${script}' exists"

            # Check if executable
            if [[ -x "${script_path}" ]]; then
                log_pass "Script '${script}' is executable"
            else
                log_warn "Script '${script}' is not executable"
            fi
        else
            log_error "Deployment script not found: scripts/deploy/${script}"
        fi
    done
}

# Check model extraction script
check_model_extractor() {
    log_info "Checking model extraction script..."

    local MODEL_EXTRACTOR="${PROJECT_ROOT}/backend/orchestration/extract_model_artifacts.py"

    if [[ -f "${MODEL_EXTRACTOR}" ]]; then
        log_pass "Model extraction script exists"

        # Check script syntax
        if python -m py_compile "${MODEL_EXTRACTOR}" 2>/dev/null; then
            log_pass "Model extraction script syntax is valid"
        else
            log_error "Model extraction script has syntax errors"
        fi
    else
        log_warn "Model extraction script not found: backend/orchestration/extract_model_artifacts.py"
    fi
}

# Check docker-compose for production
check_docker_compose() {
    log_info "Checking docker-compose..."

    if [[ -f "${PROJECT_ROOT}/backend/docker-compose.yml" ]]; then
        log_pass "docker-compose.yml exists"
    else
        log_warn "docker-compose.yml not found in backend/"
    fi

    if [[ -f "${PROJECT_ROOT}/docker-compose.prod.yml" ]]; then
        log_pass "docker-compose.prod.yml exists"
    else
        log_warn "docker-compose.prod.yml not found (may be at root level)"
    fi
}

# Check environment template
check_env_template() {
    log_info "Checking environment template..."

    if [[ -f "${PROJECT_ROOT}/.env.example" ]]; then
        log_pass ".env.example exists"
    elif [[ -f "${PROJECT_ROOT}/backend/.env.example" ]]; then
        log_pass "backend/.env.example exists"
    else
        log_warn ".env.example not found (environment template)"
    fi
}

# Generate summary
print_summary() {
    echo ""
    echo "========================================"
    echo "         DEPLOYMENT VERIFICATION SUMMARY"
    echo "========================================"
    echo ""
    echo "Passed: ${PASS_COUNT}"
    echo "Warnings: ${#WARNINGS[@]}"
    echo "Errors: ${#ERRORS[@]}"
    echo ""

    if [[ ${#ERRORS[@]} -gt 0 ]]; then
        echo -e "${RED}Errors:${NC}"
        for error in "${ERRORS[@]}"; do
            echo -e "  ${RED}✗${NC} ${error}"
        done
        echo ""
    fi

    if [[ ${#WARNINGS[@]} -gt 0 ]]; then
        echo -e "${YELLOW}Warnings:${NC}"
        for warn in "${WARNINGS[@]}"; do
            echo -e "  ${YELLOW}⚠${NC} ${warn}"
        done
        echo ""
    fi

    if [[ ${#ERRORS[@]} -eq 0 ]]; then
        echo -e "${GREEN}Deployment pipeline verification: PASSED${NC}"
        return 0
    else
        echo -e "${RED}Deployment pipeline verification: FAILED${NC}"
        return 1
    fi
}

# Main
main() {
    echo ""
    echo "========================================"
    echo "  AIOdds Phase 7.2 Deployment Verification"
    echo "========================================"
    echo ""

    check_ci_cd_workflow
    check_dockerfile
    check_model_registry
    check_deployment_architecture
    check_deployment_scripts
    check_model_extractor
    check_docker_compose
    check_env_template

    print_summary
}

main "$@"