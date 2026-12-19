# AIOdds Phase 2 Repository Standardisation Audit Report

**Date:** 2026-12-19  
**Status:** Complete  
**Prepared by:** Claude Code  

---

## Executive Summary

This audit covers the six focus areas specified for Phase 2 repository standardisation. Phase 1 (completed previously) addressed duplicate scripts, model registry path standardisation, and orphaned data/models/ cleanup. This report documents remaining inconsistencies and provides prioritized remediation recommendations.

### Key Findings at a Glance

| Audit Area | Status | Critical Issues | High Priority | Medium Priority |
|------------|--------|-----------------|---------------|-----------------|
| File Structure & Organization | ⚠️ Needs Work | 0 | 2 | 3 |
| Configuration Consistency | ⚠️ Needs Work | 0 | 3 | 2 |
| Script Organization | ⚠️ Needs Work | 1 | 1 | 1 |
| Model Registry Standardisation | ✅ Good | 0 | 1 | 1 |
| CI/CD Pipeline Review | ✅ Good | 0 | 2 | 2 |
| Code Quality Standards | ❌ Needs Work | 1 | 3 | 2 |

---

## 1. File Structure & Organization

### Current State

```
AIOdds/
├── .github/workflows/ci-cd.yml        # CI/CD pipeline (449 lines)
├── .env.example                        # Root environment template
├── scripts/deploy/                     # Deployment scripts (3 files)
├── docker-compose.prod.yml            # Production compose (root)
├── backend/
│   ├── .env.example                    # Backend environment template  
│   ├── Dockerfile                      # Multi-stage backend build
│   ├── Dockerfile.worker              # Worker image
│   ├── Dockerfile.celery              # Celery image
│   ├── alembic/                       # Database migrations
│   ├── app/                           # Main application code
│   │   ├── api/                       # API routes
│   │   ├── analysis/                  # Sport analysis engines
│   │   ├── core/                      # Core infrastructure
│   │   ├── data/                      # Data ingestion
│   │   ├── models/                    # Pydantic models
│   │   ├── schemas/                   # API schemas
│   │   ├── sports/                    # Sport-specific code
│   │   ├── workers/                   # Celery workers
│   ├── orchestration/                 # Orchestration scripts (12 files)
│   ├── tests/                         # Unit tests (7 files)
│   ├── scripts/                       # ❌ EMPTY DIRECTORY (cleaned in Phase 1)
│   └── pyproject.toml                 # Python project config
└── frontend/                          # Frontend application
```

### Issues Found

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 1.1 | Empty `backend/scripts/` directory | Medium | Directory exists but is completely empty after Phase 1 cleanup. Should be removed. |
| 1.2 | Duplicate model spec locations | Medium | `modelspec.json` exists in both `backend/app/sports/{sport}/models/{model}/modelspec.json` (authoritative) and `data/models/**/modelspec.json` (build artifacts). The latter are not used by the model registry. |
| 1.3 | Multiple ruff output files | Low | `backend/output.json`, `backend/output/ruff_issues.json`, `backend/ruff_output.json`, `backend/ruff_errors.json`, `ruff_errors.json` (root) - all appear to be debugging artifacts. |
| 1.4 | Duplicate `backend/scripts/extract_models.py` reference | Low | The file was deleted in Phase 1 but some docs may still reference it. |
| 1.5 | `backend/validate_reports.py` | Low | Unknown purpose - requires review for relevance. |

### Recommendations

1. **Remove empty `backend/scripts/` directory** - Clean up filesystem.
2. **Remove `data/models/**/modelspec.json` copies** - They are build artifacts; the authoritative specs are in `backend/app/sports/**/models/**/modelspec.json`.
3. **Clean up ruff debug output files** - Keep only if needed for CI artifact uploads.
4. **Review `backend/validate_reports.py`** - Determine if needed or remove.

---

## 2. Configuration Consistency

### Current State: Two `.env.example` Files

| Setting | Root `.env.example` | Backend `.env.example` | Status |
|---------|---------------------|------------------------|--------|
| `APP_ENV` | development | production | ⚠️ Inconsistent |
| `DEBUG` | true | false | ⚠️ Inconsistent |
| `SECRET_KEY` | placeholder | long placeholder | ⚠️ Different |
| `DATABASE_URL` | `ai_odds` db | `aiodds` db | ⚠️ Different database names |
| `REDIS_URL` | `/0` | `/0` | ✅ Consistent |
| `CELERY_BROKER_URL` | `/1` | `/0` | ⚠️ Different DB numbers |
| `CELERY_RESULT_BACKEND` | `/2` | `/0` | ⚠️ Different DB numbers |
| `MODEL_REGISTRY_PATH` | `./orchestration/model_registry.json` | `./orchestration/model_registry.json` | ✅ Consistent |
| `SPORTMONKS_API_KEY` | empty | placeholder | ✅ Both have |
| `THESPORTS_API_KEY` | empty | placeholder | ✅ Both have |
| `THE_ODDS_API_KEY` | empty | placeholder | ✅ Both have |
| Feature Flags (10) | ❌ Missing | ✅ Present | ⚠️ Backend-only |
| `WORKER_CONCURRENCY` | ❌ Missing | ✅ Present (4) | ⚠️ Backend-only |
| `APP_RELOAD` | ❌ Missing | ✅ Present (false) | ⚠️ Backend-only |

### Additional Configuration Files

- **`backend/pyproject.toml`** - Contains ruff, mypy, pytest configuration. Well-structured.
- **`backend/alembic.ini`** - Database migration config. Standard.
- **`backend/Dockerfile`, `Dockerfile.worker`, `Dockerfile.celery`** - Multi-stage builds. Builder, model-serving, and runtime stages present.
- **`backend/docker-compose.yml`, `docker-compose.prod.yml`** - Development and production compose.
- **`backend/Railway.toml`**, **`fly.toml`** - Platform-specific configs.

### Issues Found

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 2.1 | Two `.env.example` files with different defaults | High | Root and backend have conflicting defaults for APP_ENV, DEBUG, DATABASE_URL, Celery Redis DB numbers. |
| 2.2 | Backend `.env.example` has feature flags root doesn't | High | 7 feature flags only in backend version; root version is incomplete. |
| 2.3 | Celery Redis database inconsistency | High | Root uses `/1` (broker) and `/2` (result); backend uses `/0` for both. Could cause runtime issues. |
| 2.4 | Database name inconsistency | Medium | Root uses `ai_odds`; backend uses `aiodds` (no underscore). |
| 2.5 | `SECRET_KEY` placeholder length differs | Low | Root: short placeholder; Backend: 32+ char placeholder (matches Pydantic validation). |

### Recommendations

1. **Consolidate to single `.env.example`** - Keep backend version as primary (more complete), remove root version or make it a symlink.
2. **Standardize Celery Redis DB numbers** - Use `/0` for both broker and result (as in backend) for consistency with `REDIS_URL`.
3. **Standardize database name** - Use `aiodds` (no underscore) consistently.
4. **Add feature flags to root if kept** - Or document that backend `.env.example` is authoritative.

---

## 3. Script Organization

### Current State

| Location | Scripts | Status |
|----------|---------|--------|
| `scripts/deploy/heroku.sh` | Heroku deployment | ✅ Active |
| `scripts/deploy/railway.sh` | Railway deployment | ✅ Active |
| `scripts/deploy/fly.sh` | Fly.io deployment | ✅ Active |
| `scripts/deploy/verify.sh` | Deployment verification | ⚠️ Has bug |
| `backend/orchestration/extract_model_artifacts.py` | Model extraction (primary) | ✅ Active, 659 lines |
| `backend/orchestration/model_registry.py` | Registry management | ✅ Active |
| `backend/orchestration/model_validation.py` | Validation utilities | ✅ Active |
| `backend/orchestration/dataset_prep.py` | Dataset preparation | ✅ Active |
| `backend/orchestration/training_*.py` | Training pipeline (3 files) | ✅ Active |
| `backend/orchestration/probability_calibration.py` | Calibration | ✅ Active |
| `backend/scripts/` | **Empty** | ❌ Remove |

### Issues Found

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 3.1 | `verify.sh` references deleted `scripts/extract_models.py` | **Critical** | Line 195 checks for `scripts/extract_models.py` which was deleted in Phase 1. Should reference `backend/orchestration/extract_model_artifacts.py`. |
| 3.2 | Empty `backend/scripts/` directory | Medium | No purpose; was cleaned in Phase 1. |
| 3.3 | Deployment scripts not executable by default | Medium | `verify.sh` checks executability but scripts may not have +x bit set in git. |

### Recommendations

1. **Fix `verify.sh` line 195** - Change `scripts/extract_models.py` to `backend/orchestration/extract_model_artifacts.py`.
2. **Remove `backend/scripts/` directory** - Empty, no purpose.
3. **Ensure deployment scripts have executable bit** - `chmod +x scripts/deploy/*.sh` and commit.

---

## 4. Model Registry Standardisation

### Current State

**Registry file:** `backend/orchestration/model_registry.json`

**Format:** Keys use `{sport}:{model_id}:{version}` convention (e.g., `basketball:basketball_baseline_logistic:v1`)

**Registered Models:** 3 (basketball, cricket, volleyball)

**Each entry includes:**
- Disclaimer (mock data notice)
- Model metadata (ID, sport, version, feature schema, record counts, task, hyperparameters)
- Verification status: `EXTRACTION_VERIFIED`
- Sport separation config (cricket has format subgroups)
- Evidence references (commit hash)
- Reproducibility metadata (seed, split strategy)
- Timestamps (created_at, extraction_timestamp)
- Artifact path (relative to project root)
- Lifecycle status: `ACTIVE`
- SHA256 checksum
- File size

### Issues Found

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 4.1 | `_metadata.extraction_method` is stale | Medium | Value is `"extract_models.py"` but should be `"extract_model_artifacts.py"` (current script name). |
| 4.2 | Model spec duplication | Low | `modelspec.json` duplicated between `backend/app/sports/**` (authoritative) and `data/models/**` (unused copies). |

### Recommendations

1. **Update `_metadata.extraction_method`** - Change to `"extract_model_artifacts.py"` in `model_registry.json`.
2. **Remove `data/models/**/modelspec.json` copies** - Not referenced by registry; authoritative source is `backend/app/sports/**`.

---

## 5. CI/CD Pipeline Review

### Current State: `.github/workflows/ci-cd.yml`

**Jobs (10 total):**
1. `test` - Lint (ruff), type check (mypy), unit tests, security audit
2. `frontend-tests` - ESLint, TypeScript, tests, build
3. `build-validation` - Docker build validation (builder stage)
4. `build` - Multi-platform Docker build & push (4 images)
5. `model-extraction` - Runs `extract_model_artifacts.py`, commits registry updates
6. `deployment-validation` - Placeholder validation
7. `environment-validation` - Placeholder service checks
8. `deploy-staging` - Docker Compose / Heroku staging deploy
9. `deploy-production` - Full production deploy (needs model-extraction)
10. `model-deploy` - Prepares model artifacts for deployment
11. `notify` - Slack notification
12. `cleanup` - Docker system prune

### Issues Found

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 5.1 | Redundant `--no-commit` + manual commit | Medium | Line 392: script runs with `--no-commit`, but lines 407-415 do manual git commit. Either remove `--no-commit` from script call or remove manual commit step. |
| 5.2 | `model-extraction` runs on `develop` branch | Medium | Line 366: runs on both main and develop. Model registry commits on develop may pollute history. Consider main-only. |
| 5.3 | Sport-specific image tagging hardcoded | Low | Lines 326-357: Hardcoded sport/model tags. Should derive from model registry dynamically. |
| 5.4 | `deployment-validation` and `environment-validation` are placeholders | Low | Jobs just echo; no real validation. |

### Recommendations

1. **Remove redundancy** - Either use script's built-in commit (remove `--no-commit`) or keep `--no-commit` and let workflow handle commit (current approach is fine but confusing).
2. **Restrict model-extraction to main branch** - Avoid registry commits on feature branches.
3. **Dynamic sport tagging** - Read model registry to generate sport-specific tags instead of hardcoding.
4. **Implement real validation** - Add actual health checks to validation jobs.

---

## 6. Code Quality Standards

### Ruff Linting Results

**Total Errors: 534** (2 auto-fixable)

| Error Code | Count | Description |
|------------|-------|-------------|
| ANN001 | ~150 | Missing type annotation for function arguments |
| ANN206 | ~50 | Missing return type annotation for classmethods |
| BLE001 | ~40 | Blind `except Exception` catching |
| PLR2004 | ~60 | Magic values in comparisons (should be constants) |
| TRY003 | ~30 | Long exception messages outside exception class |
| B008 | ~25 | Function calls in default arguments |
| F821 | ~15 | Undefined names (potential bugs) |
| PLR0915 | ~10 | Too many statements in function (>50) |
| Other | ~154 | Various other codes |

### Files with Most Issues

| File | Error Count | Primary Issues |
|------|-------------|----------------|
| `backend/app/api/data/router.py` | ~60 | ANN001, ANN206, TRY003, PLR2004, B008, F821, BLE001 |
| `backend/app/api/v1/alerts.py` | ~45 | B008, ANN001, ANN206 |
| `backend/app/api/v1/matches.py` | ~40 | ANN001, ANN206, PLR2004 |
| `backend/app/api/v1/opportunities.py` | ~35 | ANN001, ANN206 |
| `backend/app/api/v1/odds.py` | ~30 | ANN001, ANN206 |
| `backend/app/analysis/providers/base.py` | ~25 | BLE001, ANN001 |
| `backend/app/analysis/providers/health_monitor.py` | ~20 | ANN001, PLR2004 |
| `backend/app/analysis/volleyball/*.py` | ~60 | ANN001, ANN206, PLR2004 |
| `backend/app/core/providers/*.py` | ~40 | ANN001, ANN206, BLE001 |
| `backend/app/models/*.py` | ~30 | ANN001, ANN206 |
| `backend/orchestration/*.py` | ~50 | ANN001, ANN206, PLR0915 |
| `backend/tests/*.py` | ~60 | PLR2004 (test constants), ANN001 |

### Mypy Type Checking

Not yet run, but expected to have issues given the ANN001/ANN206 count.

### Issues Found

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 6.1 | **534 ruff errors** | **Critical** | Blocks CI lint job; indicates widespread type annotation gaps and code quality issues. |
| 6.2 | `F821` undefined names | **Critical** | Potential runtime bugs (e.g., `get_health_checker` in router.py). |
| 6.3 | `BLE001` blind except | High | Catching bare `Exception` hides bugs; should catch specific exceptions. |
| 6.4 | `PLR0915` too many statements | Medium | Functions exceed 50 statements; should be refactored. |
| 6.5 | `B008` function calls in defaults | Medium | Mutable/default evaluation issues (e.g., `Query(...)` in defaults). |
| 6.6 | `PLR2004` magic values | Medium | Hardcoded constants should be named. |

### Recommendations

1. **Fix `F821` undefined names immediately** - These are potential runtime crashes.
2. **Run `ruff check --fix`** - Auto-fix the 2 fixable issues.
3. **Add type annotations** - Prioritize ANN001/ANN206 in API routes and core modules.
4. **Replace blind except** - Catch specific exception types.
5. **Extract magic values to constants** - Module-level constants for repeated values.
6. **Refactor long functions** - Split functions exceeding 50 statements.
7. **Fix default argument issues** - Move `Query()` calls inside function bodies.
8. **Run mypy** - After ruff fixes, run mypy to catch type issues.

---

## Phase 1 Summary (Completed)

| Task | Status | Notes |
|------|--------|-------|
| Remove duplicate `scripts/extract_models.py` | ✅ Done | Deleted in commit 52b0eaa |
| Standardize model registry path to `./orchestration/model_registry.json` | ✅ Done | Both .env.example and config.py use this path |
| Clean orphaned `data/models/` directory | ✅ Done | Removed duplicate model specs |
| Fix CI/CD workflow issues | ✅ Done | Trailing newlines, job dependencies |

---

## Prioritized Remediation Plan

### Immediate (Critical - Block CI/Production)

| Priority | Task | Effort | Files |
|----------|------|--------|-------|
| 1 | Fix 534 ruff errors (start with F821 undefined names) | High | Multiple backend files |
| 2 | Fix `verify.sh` reference to deleted script | Low | `scripts/deploy/verify.sh:195` |
| 3 | Remove empty `backend/scripts/` directory | Trivial | `backend/scripts/` |

### High Priority (This Sprint)

| Priority | Task | Effort | Files |
|----------|------|--------|-------|
| 4 | Consolidate `.env.example` files | Medium | `.env.example`, `backend/.env.example` |
| 5 | Fix Celery Redis DB number inconsistency | Low | Both `.env.example` files |
| 6 | Update `model_registry.json` metadata | Trivial | `backend/orchestration/model_registry.json:128` |
| 7 | Remove redundant `--no-commit` in CI/CD | Low | `.github/workflows/ci-cd.yml:392` |

### Medium Priority (Next Sprint)

| Priority | Task | Effort | Files |
|----------|------|--------|-------|
| 8 | Remove `data/models/**/modelspec.json` duplicates | Low | `data/models/**` |
| 9 | Clean up ruff debug output files | Low | `backend/output*.json`, `ruff_errors.json` |
| 10 | Fix blind except (BLE001) | Medium | Multiple files |
| 11 | Add type annotations (ANN001/ANN206) | High | API routes, core modules |
| 12 | Dynamic sport tagging in CI/CD | Medium | `.github/workflows/ci-cd.yml` |

### Low Priority (Backlog)

| Priority | Task | Effort | Files |
|----------|------|--------|-------|
| 13 | Refactor long functions (PLR0915) | Medium | Various |
| 14 | Extract magic values to constants | Low | Various |
| 15 | Fix default argument issues (B008) | Low | Various |
| 16 | Implement real deployment/environment validation | Medium | CI/CD workflow |
| 17 | Review `backend/validate_reports.py` | Low | `backend/validate_reports.py` |
| 18 | Make deployment scripts executable | Trivial | `scripts/deploy/*.sh` |

---

## Appendix: Key File References

| File | Purpose | Lines |
|------|---------|-------|
| `.github/workflows/ci-cd.yml` | CI/CD pipeline | 643 |
| `backend/orchestration/extract_model_artifacts.py` | Model extraction script | 659 |
| `backend/orchestration/model_registry.json` | Model registry | 131 |
| `scripts/deploy/verify.sh` | Deployment verification | 298 |
| `backend/app/core/config.py` | Pydantic settings | 109 |
| `.env.example` | Root env template | 128 |
| `backend/.env.example` | Backend env template | 109 |
| `backend/pyproject.toml` | Python tool config | ~100 |

---

*End of Audit Report*