---
name: codebase-inventory
description: Comprehensive repository inventory for AIOdds project
metadata:
  type: project
---

# AIOdds Codebase Inventory

**Date:** 2026-12-19  
**Inventory Phase:** 1 of 5 (Repository Inventory)  
**Purpose:** Complete classification of all repository assets for standardisation planning

---

## Executive Summary

| Category | Count | Key Files |
|----------|-------|-----------|
| Production Python Code | 56 | app/**/*.py, orchestration/**/*.py |
| Tests | 7 | tests/**/*.py |
| Configuration | 12 | pyproject.toml, Dockerfile.*, *.yml, *.toml, *.ini, *.json |
| Documentation | 15 | *.md, docs/**/*.md |
| Generated Artifacts | 8 | *.pkl, *.log, cache/*.db, __pycache__/ |
| Model Files | 9 | *.pkl, modelspec.json |
| Frontend | 4 | frontend/**/*.{ts,js,json} |
| Deployment | 6 | docker-compose*.yml, fly.toml, scripts/deploy/ |

---

## Phase 1: Repository Inventory

### [ESSENTIAL - Production Code]

#### Core Application Entry Point
- `backend/app/main.py` - FastAPI application factory and lifespan management

#### API Layer
- `backend/app/api/__init__.py` - API package initialization
- `backend/app/api/data/router.py` - Data API router
- `backend/app/api/v1/router.py` - V1 API router configuration
- `backend/app/api/v1/alerts.py` - Alerts endpoints
- `backend/app/api/v1/health.py` - Health check endpoints
- `backend/app/api/v1/matches.py` - Match data endpoints
- `backend/app/api/v1/odds.py` - Odds data endpoints
- `backend/app/api/v1/opportunities.py` - Opportunity detection endpoints
- `backend/app/api/websocket.py` - WebSocket connection handling

#### Database Layer
- `backend/app/models/__init__.py` - Models package
- `backend/app/models/alert.py` - Alert Pydantic model
- `backend/app/models/backtest.py` - Backtest model
- `backend/app/models/competition.py` - Competition model
- `backend/app/models/match.py` - Match model
- `backend/app/models/odds.py` - Odds model
- `backend/app/models/opportunity.py` - Opportunity model
- `backend/app/models/player.py` - Player model
- `backend/app/models/sport.py` - Sport model
- `backend/app/models/team.py` - Team model
- `backend/app/models/user.py` - User model
- `backend/app/models/venue.py` - Venue model
- `backend/app/models/volleyball.py` - Volleyball specific model
- `backend/app/schemas/alert.py` - Alert schema with ConfigDict
- `backend/app/schemas/match.py` - Match schema
- `backend/app/schemas/odds.py` - Odds schema
- `backend/app/schemas/opportunity.py` - Opportunity schema
- `backend/app/schemas/query.py` - Query parameters schema
- `backend/app/core/database.py` - Database connection and session management
- `backend/app/sports/base/models.py` - Base sport model interface

#### Configuration & Settings
- `backend/app/core/config.py` - Application configuration and settings
- `backend/app/core/logging.py` - Logging setup and configuration

#### Model Loading & Registry
- `backend/app/core/model_loader.py` - Model loading infrastructure
- `backend/app/core/sport_registry.py` - Sport model registry

#### Provider Infrastructure
- `backend/app/core/providers/__init__.py` - Providers package
- `backend/app/core/providers/base_provider.py` - Base provider interface
- `backend/app/core/providers/basketball_provider.py` - Basketball data provider
- `backend/app/core/providers/cricket_provider.py` - Cricket data provider
- `backend/app/core/providers/volleyball_provider.py` - Volleyball data provider
- `backend/app/core/providers/health.py` - Provider health checks
- `backend/app/core/providers/mock_provider.py` - Mock provider for testing
- `backend/app/core/providers/unified_provider.py` - Unified provider chain
- `backend/app/core/providers/config.py` - Provider configuration

#### Data Ingestion
- `backend/app/data/ingestion/__init__.py` - Ingestion package
- `backend/app/data/ingestion/historical.py` - Historical data ingestion
- `backend/app/data/ingestion/live.py` - Live data ingestion
- `backend/app/data/ingestion/odds.py` - Odds data ingestion
- `backend/app/ingestion/base/provider.py` - Base ingestion provider

#### Workers
- `backend/app/workers/celery.py` - Celery application setup
- `backend/app/workers/tasks.py` - Celery background tasks

---

### [ESSENTIAL - Business Logic Engines]

#### Basketball Analysis
- `backend/app/analysis/basketball/baseline_engine.py` - Basketball baseline model

#### Cricket Analysis
- `backend/app/analysis/cricket/baseline_engine.py` - Cricket baseline model

#### Volleyball Analysis (COMPLETE - Verified)
- `backend/app/analysis/volleyball/engine.py` - Core volleyball intelligence engine
- `backend/app/analysis/volleyball/engine_wrapper.py` - Volleyball model wrapper with SportModel interface
- `backend/app/analysis/volleyball/features.py` - Volleyball feature extraction
- `backend/app/analysis/volleyball/probability.py` - Probability calculations
- `backend/app/analysis/volleyball/baseline_engine.py` - Basketball baseline model

#### Provider Infrastructure (Analysis Layer)
- `backend/app/analysis/providers/__init__.py` - Analysis providers package
- `backend/app/analysis/providers/base.py` - Custom exception classes, ProviderResult, PriorityProvider
- `backend/app/analysis/providers/health_monitor.py` - Provider health monitoring with health_registry

---

### [ESSENTIAL - Development]

#### Database Migrations
- `backend/alembic.ini` - Alembic configuration
- `backend/alembic/env.py` - Migration environment setup
- `backend/alembic/versions/0001_initial_schema.py` - Initial schema migration

#### Orchestration Scripts
- `backend/orchestration/dataset_prep.py` - Dataset preparation
- `backend/orchestration/extract_model_artifacts.py` - Model extraction and registry sync
- `backend/orchestration/model_registry.py` - Model registry management
- `backend/orchestration/model_validation.py` - Model validation utilities
- `backend/orchestration/probability_calibration.py` - Probability calibration
- `backend/orchestration/training_config.py` - Training configuration
- `backend/orchestration/training_implementation.py` - Training implementation
- `backend/orchestration/training_pipeline.py` - Training pipeline orchestration
- `backend/orchestration/BLOCKERS.md` - Current blockers document
- `backend/orchestration/DEPLOYMENT_ARCHITECTURE.md` - Deployment architecture guide
- `backend/orchestration/EXECUTION_LOG.md` - Execution log
- `backend/orchestration/FIX_54_WORKFLOW.md` - Fix workflow documentation
- `backend/orchestration/MASTER_PLAN.md` - Master project plan
- `backend/orchestration/PHASES.md` - Phase definitions
- `backend/orchestration/PHASE_7_2_RUNBOOK.md` - Runbook for Phase 7.2
- `backend/orchestration/acceptance/phase4_feature_engineering.md` - Feature engineering acceptance criteria
- `backend/orchestration/deployment/` - Deployment scripts directory
- `backend/orchestration/model_registry.json` - Model registry with SHA-256 checksums
- `backend/orchestration/reporting/` - Reporting system

---

### [TESTS - Validation]
- `backend/tests/__init__.py` - Tests package
- `backend/tests/conftest.py` - Pytest configuration and fixtures
- `backend/tests/unit/test_api_alerts.py` - Alert API tests
- `backend/tests/unit/test_api_health.py` - Health API tests
- `backend/tests/unit/test_api_matches.py` - Match API tests
- `backend/tests/unit/test_api_opportunities.py` - Opportunity API tests
- `backend/tests/unit/test_model_loader.py` - Model loader tests
- `backend/tests/unit/test_volleyball_features.py` - Volleyball feature tests

---

### [DOCUMENTATION]
- `README.md` - Project README
- `DECISIONS.md` - Architectural decisions
- `DEVELOPMENT_PLAN.md` - Development roadmap

#### Backend Memory Documentation
- `backend/memory/audit-complete.md` - Audit completion summary
- `backend/memory/audit-continued.md` - Audit continuation
- `backend/memory/audit-docker-fix.md` - Docker fix summary
- `backend/memory/deployment-naming-conventions.md` - Naming conventions
- `backend/memory/deployment-standards-summary.md` - Standards summary
- `backend/memory/final-deployment-status.md` - Final deployment status
- `backend/memory/memory-index-updated.md` - Memory index
- `backend/memory/summary-final-answer.md` - Summary
- `backend/memory/ultracode-completion-confirmation.md` - Ultracode confirmation

#### Orchestration Documentation
- `backend/PHASE_6_COMPLETION_SUMMARY.md` - Phase 6 summary
- `backend/PHASE_7_2_COMPLETION_SUMMARY.md` - Phase 7.2 summary (COMPLETED)
- `backend/PHASE_7_3_COMPLETION_SUMMARY.md` - Phase 7.3 summary
- `backend/PHASE_7_INIT_SUMMARY.md` - Phase 7 initial summary
- `backend/orchestration/model_architecture_basketball.md` - Architecture docs
- `backend/orchestration/model_architecture_cricket.md` - Architecture docs
- `backend/orchestration/model_architecture_volleyball.md` - Architecture docs
- `backend/orchestration/reporting/REPORTING_STANDARD.md` - Reporting standard
- `backend/orchestration/reporting/basketball_evaluation.md` - Evaluation report
- `backend/orchestration/reporting/cricket_evaluation.md` - Evaluation report
- `backend/orchestration/reporting/volleyball_evaluation.md` - Evaluation report
- `backend/orchestration/reporting/templates/` - Report templates

#### Docs
- `docs/deployment-guide.md` - Deployment guide

---

### [GENERATED ARTEFCTS]

#### Model Files (Production)
- `backend/app/sports/basketball/models/basketball_baseline_logistic/v1.pkl` - Basketball model
- `backend/app/sports/cricket/models/cricket_baseline_logistic/v1.pkl` - Cricket model
- `backend/app/sports/volleyball/models/volleyball_baseline_logistic/v1.pkl` - Volleyball model

#### Model Feature Files
- `backend/app/sports/basketball/features.py` - Basketball features
- `backend/app/sports/cricket/features.py` - Cricket features
- `backend/app/sports/volleyball/features.py` - Volleyball features

#### Model Specification Files
- `backend/app/sports/basketball/models/basketball_baseline_logistic/modelspec.json` - Model spec (AUTHORITATIVE)
- `backend/app/sports/cricket/models/cricket_baseline_logistic/modelspec.json` - Model spec (AUTHORITATIVE)
- `backend/app/sports/volleyball/models/volleyball_baseline_logistic/modelspec.json` - Model spec (AUTHORITATIVE)
- `data/models/**/modelspec.json` - Model spec copies (NOT USED - model registry references backend/app/sports paths)

#### Checkpoint Models
- `backend/data/models/checkpoints/basketball_baseline_logistic_v1.pkl`
- `backend/data/models/checkpoints/cricket_baseline_logistic_v1.pkl`
- `backend/data/models/checkpoints/volleyball_baseline_logistic_v1.pkl`

#### Ruff Output Files
- `backend/output.json` - Raw output
- `backend/output/ruff_issues.json` - Ruff issues output
- `backend/ruff_output.json` - Ruff output
- `backend/ruff_errors.json` - Ruff errors
- `ruff_errors.json` - Ruff errors (root)

#### Deployment Output
- `backend/deployment_report.md` - Deployment report

#### Test Artifacts
- `backend/.pytest_cache/README.md` - Pytest cache
- `.pytest_cache/README.md` - Pytest cache

#### Model Export Data
- `backend/provider_exports.json` - Provider exports registry

---

### [TEMPORARY / CACHE FILES]

#### Python Cache
- `backend/app/**/__pycache__/` - Python bytecode (all modules)
- `backend/alembic/__pycache__/`
- `backend/app/analysis/**/__pycache__/`
- `backend/app/api/**/__pycache__/`
- `backend/app/core/providers/__pycache__/`
- `backend/app/data/ingestion/__pycache__/`
- `backend/app/models/__pycache__/`
- `backend/app/schemas/__pycache__/`
- `backend/app/sports/**/__pycache__/`
- `backend/orchestration/__pycache__/`
- `backend/orchestration/reporting/__pycache__/`
- `backend/tests/__pycache__/`

#### Type Checker Cache
- `backend/.mypy_cache/3.11/cache.*.db` - 16 mypy cache databases
- `.mypy_cache/3.15/cache.*.db` - 16 mypy cache databases (Python 3.15)

#### Ruff Cache
- `backend/.ruff_cache/` - Ruff linting cache
- `.ruff_cache/` - Ruff cache (root)

#### Pytest Cache
- `backend/.pytest_cache/` - Pytest cache
- `.pytest_cache/` - Pytest cache (root)

---

### [DUPLICATED FILES]

| Primary Location | Duplicate | Notes |
|-----------------|-----------|-------|
| `backend/app/main.py` | N/A | Main entry point |
| `backend/app/sports/**/modelspec.json` | `data/models/**/modelspec.json` | Model specifications duplicated |
| `backend/orchestration/model_registry.json` | N/A | Model registry (primary) |

---

### [POTENTIALLY OBSOLETE FILES]

| File | Reason | Recommendation |
|------|--------|----------------|
| `backend/tests/unit/test_volleyball_features.py` | Feature extraction implemented in `app/analysis/volleyball/features.py` | Review if redundant |
| `backend/scripts/extract_models.py` | Alternative to `backend/orchestration/extract_model_artifacts.py` | Consolidate or verify purpose |
| `data/models/**/modelspec.json` | Mirrors `backend/app/sports/**/modelspec.json` | May be build artifacts |
| `backend/output/*.json` | Debug/development output files | Review for continued relevance |
| `backend/output.json` | Root-level debug output | May be temporary |
| `ruff_errors.json` | Root-level error output | May be temporary |
| `backend/ruff_output.json` | Duplicate error output | May be temporary |

---

### [UNSURE / SPECIAL PURPOSE]

| File | Uncertainty | Required Review |
|------|-------------|-----------------|
| `backend/orchestration/BLOCKERS.md` | Current blockers - needs context | Review with team |
| `backend/orchestration/WORKFLOW_STATE.json` | Workflow state tracking | Determine if needed |
| `backend/orchestration/extract_model_artifacts.py` | Primary model extraction script | Verify as essential |
| `scripts/extract_models.py` | Alternative model extraction | Differentiate from orchestration version |
| `backend/validate_reports.py` | Report validation script | Understand usage |
| `backend/app/models/volleyball.py` | Volleyball model definition | Check if duplicate |

---

### [FRONTEND FILES]
- `frontend/Dockerfile` - Frontend build
- `frontend/package.json` - NPM dependencies
- `frontend/package-lock.json` - NPM lock file
- `frontend/tsconfig.json` - TypeScript config
- `frontend/tsconfig.node.json` - TypeScript node config

---

### [CONFIGURATION FILES]
- `backend/pyproject.toml` - Python project config, ruff, mypy, pytest settings
- `backend/alembic.ini` - Database migration config
- `backend/Dockerfile` - Multi-stage build for backend
- `backend/Dockerfile.worker` - Worker image (if exists)
- `backend/Dockerfile.celery` - Celery image (if exists)
- `backend/docker-compose.yml` - Development compose
- `backend/docker-compose.prod.yml` - Production compose
- `backend/Railway.toml` - Railway deployment config
- `fly.toml` - Fly.io deployment config
- `backend/.github/workflows/ci-cd.yml` - CI/CD pipeline

---

## Summary Statistics

| Metric | Count |
|--------|-------|
| Total Python source files | 56 |
| Total test files | 7 |
| Model pickle files | 9 |
| JSON config/data files | 14 |
| Markdown documentation | 15 |
| Docker config files | 4 |
| YAML workflow files | 1 |
| Python cache directories | 14 |
| Mypy cache databases | 32 |

---

## Next Inventory Steps Required

1. Review BLOCKERS.md for current development constraints
2. Clarify relationship between:
   - `scripts/extract_models.py` and `backend/orchestration/extract_model_artifacts.py`
   - `data/models/**` and `backend/app/sports/**` directories
3. Verify which `.pkl` files are actively used vs duplicated
4. Document deployment script requirements
5. Identify all environment variable dependencies

---

*Inventory compiled: Phase 1 of 5 complete*