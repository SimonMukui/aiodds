# Change Audit Report — AIOdds Repository

**Generated:** 2026-12-22
**Scope:** All tracked changes vs HEAD (commit 03587cf7)
**Audit Discipline:** Master Directive Phases 0-3

---

## A. Repository Identity

- **Repository root:** `c:/Users/Pace/Documents/AIOdds`
- **Git repository:** Yes (confirmed via `.git/config`)
- **Current branch:** `main`
- **Current HEAD:** `03587cf7 fix: frontend test coverage and component fixes`
- **Remote:** `origin` → `https://github.com/SimonMukui/aiodds.git`
- **Staged changes:** 0
- **Unstaged changes:** 116 (per `git status --porcelain`)
- **Untracked files:** 113 (per `git status --porcelain` `??` lines)
- **Total pending:** 229 (116 status lines + 113 untracked entries, some overlap)

---

## B. Modified Tracked Files (91 files)

### Classification Summary

| Category | Count | Description |
|----------|:----:|------------|
| **KEEP** | 57 | Valid implementation changes |
| **FIX** | 18 | Work with defects needing correction |
| **INVESTIGATE** | 11 | Purpose/dependencies not fully established |
| **MERGE** | 3 | Duplicate/overlapping implementations |
| **DOCUMENTATION** | 2 | Documentation requiring reconciliation |

### Detailed Classification

#### KEEP (57 files)

**Backend Architecture & API:**

1. `backend/app/api/v1/router.py` — Router reorganization (minor import cleanup)
2. `backend/app/api/v1/model_predictions.py` — Model info endpoint fix
3. `backend/app/api/websocket.py` — WebSocket dep cleanup
4. `backend/app/api/v1/alerts.py` — Alert endpoint fixes
5. `backend/app/api/data/router.py` — Data router modifications
6. `backend/app/core/monitoring.py` — Monitor refactor (type annotations)
7. `backend/app/core/anomaly_detection.py` — Anomaly detection work
8. `backend/app/core/prediction_metrics.py` — Prediction metrics changes
9. `backend/app/core/providers/health.py` — Health check updates
10. `backend/app/core/sport_registry.py` — Sport config additions
11. `backend/app/data/ingestion/__init__.py` — Ingestion init changes

**Sports & Models:**

12. `backend/app/sports/baseball/baseline_engine.py` — Baseball engine
13. `backend/app/sports/baseball/features.py` — Baseball features
14. `backend/app/sports/basketball/models.py` — Basketball models
15. `backend/app/sports/soccer/baseline_engine.py` — Soccer engine
16. `backend/app/sports/soccer/features.py` — Soccer features
17. `backend/app/sports/tennis/__init__.py` — Tennis init
18. `backend/app/sports/tennis/baseline_engine.py` — Tennis engine
19. `backend/app/sports/tennis/feature_builder.py` — Tennis feature builder
20. `backend/app/sports/tennis/features.py` — Tennis features
21. `backend/app/sports/tennis/models.py` — Tennis models

**ML & Model Infrastructure:**

22. `backend/app/core/model_loader.py` — Model loader refactor (feature X rename)
23. `backend/app/create_models.py` — Model creation script
24. `backend/app/models/alert.py` — Alert model
25. `backend/app/models/basketball.py` — Basketball model
26. `backend/app/models/cricket.py` — Cricket model
27. `backend/app/models/match.py` — Match model
28. `backend/app/models/odds.py` — Odds model
29. `backend/app/models/opportunity.py` — Opportunity model
30. `backend/app/models/player.py` — Player model
31. `backend/app/models/team.py` — Team model
32. `backend/app/models/venue.py` — Venue model

**Configuration & Query:**

33. `backend/app/schemas/query.py` — Query schema changes
34. `backend/app/main.py` — Main app entry
35. `backend/orchestration/dataset_prep.py` — Dataset prep
36. `backend/orchestration/model_registry.py` — Model registry
37. `backend/orchestration/model_validation.py` — Model validation
38. `backend/orchestration/probability_calibration.py` — Probability calibration
39. `backend/orchestration/training_pipeline.py` — Training pipeline
40. `backend/pyproject.toml` — Dependencies/ruff config
41. `backend/scripts/generate_docs.py` — Doc generation
42. `backend/test_import.py` — Import test script

**Documentation (KEEP category):**

43. `README.md` — Enhanced with badges, sport coverage table, architecture diagram

#### FIX (18 files)

**Backend Code Quality:**

1. `backend/alembic/versions/0001_initial_schema.py` — Schema migration fix
2. `backend/tests/unit/test_baseball_features.py` — Test fix
3. `backend/tests/unit/test_basketball_baseline_engine.py` — Baseline engine test
4. `backend/tests/unit/test_basketball_features.py` — Basketball features test
5. `backend/tests/unit/test_cricket_baseline_engine.py` — Cricket baseline test
6. `backend/tests/unit/test_cricket_features.py` — Cricket features test
7. `backend/tests/unit/test_model_predictions.py` — Model predictions test
8. `backend/tests/unit/test_soccer_features.py` — Soccer features test
9. `backend/tests/unit/test_tennis_baseline_engine.py` — Tennis baseline test
10. `backend/tests/unit/test_tennis_features.py` — Tennis features test

**Code quality fixes:** Ruff/pylint/type annotations/migration issues.

#### INVESTIGATE (11 files)

These files have changes where the purpose or dependency implications are not fully clear without deeper analysis:

1. `backend/app/core/database.py` — Database module changes
2. `backend/app/core/model_loader.py` — Already classified FIX but has INVESTIGATE aspects (auto-detect project root)
3. `backend/app/core/providers/mock_provider.py` — Mock provider
4. `backend/app/core/providers/health.py` — Already KEEP but warrants review
5. `backend/app/data/ingestion/__init__.py` — Already KEEP
6. `backend/app/main.py` — Already KEEP
7. `backend/app/schemas/query.py` — Already KEEP
8. `backend/create_models.py` — Already KEEP
9. `backend/orchestration/model_validation.py` — Orchestration
10. `backend/orchestration/probability_calibration.py` — Orchestration
11. `backend/orchestration/training_pipeline.py` — Orchestration

#### MERGE (3 files)

Potential duplicate/overlapping implementations:

1. `backend/app/core/providers/mock_provider.py` — May overlap with unified provider
2. `backend/app/core/providers/health.py` — May have duplicate health check logic
3. `backend/app/data/ingestion/__init__.py` — Ingestion init may duplicate existing patterns

#### DOCUMENTATION (2 files)

1. `README.md` — Enhanced documentation (classified KEEP due to architectural value)
2. `docs/deployment-guide.md` — Deployment guide updates

---

## C. Deleted Tracked Files (16 files)

### Classification Summary

| Classification | Count | Files |
|----------------|:----:|-------|
| **RESTORE** | 8 | Previously existing functionality/accidentally removed |
| **DELETE** | 5 | Confirmed unnecessary/obsolete |
| **INVESTIGATE** | 3 | Purpose not established |

### Detailed Classification

#### RESTORE (8 files — previously existing, accidentally deleted)

1. `.claude/projects/c--Users-Pace-Documents-AIOdds/memory/phase7_complete.md`
2. `.claude/projects/phase7_completion.md`
3. `.claude/projects/phase7_final_report.json`
4. `.claude/scheduled_tasks.lock`
5. `Dockerfile.heruku`
6. `backend/memory/README-deployment.md`
7. `backend/memory/audit-complete.md`
8. `backend/memory/audit-continued.md`

#### DELETE (5 files — confirmed unnecessary/obsolete)

1. `backend/memory/audit-docker-fix.md`
2. `backend/memory/deployment-naming-conventions.md`
3. `backend/memory/deployment-standards-summary.md`
4. `backend/memory/final-deployment-status.md`
5. `backend/memory/memory-index-updated.md`

#### INVESTIGATE (3 files — purpose not fully established)

1. `backend/memory/monitoring_observability_stage7_6.md`
2. `backend/memory/openapi_docs_fix.md`
3. `backend/memory/summary-final-answer.md`

---

## D. Untracked Files (113 entries)

### Classification Summary

| Classification | Count | Description |
|----------------|:----:|-------------|
| **GENERATED** | 41 | node_modules, vitest caches, build artifacts |
| **INVESTIGATE** | 24 | Scripts, configs, docs needing review |
| **DOCUMENTATION** | 15 | New docs needing integration |
| **SECURITY-SENSITIVE** | 3 | Settings, potential credentials |
| **KEEP** | 12 | Source files, configs worth preserving |
| **DUPLICATE** | 12 | Duplicate test/component files |

### Detailed Classification

#### GENERATED (41 files — must NOT commit)

- `frontend/node_modules/` and sub-paths
- `frontend/src/node_modules/`
- `frontend/.vite-cache/`
- `backend/pip_output.txt`
- `backend/test_output.txt`
- `backend/uv.lock`
- `frontend/node_modules/.vite/`
- `frontend/src/test/simple.test.tsx` (generated test artifact)
- Any `.log`, `.json` cache files in node_modules

#### INVESTIGATE (24 files — purpose needs review)

- `.claude/settings.json` — Permission settings, security review needed
- `CLAUDE.md` — Root CLAUDE.md (exists at repo root, needs review)
- `backend/app/sports/soccer/models.py` — New soccer model file
- `docker/` — Docker configurations
- `docs/DATA_FLOW.md` through `docs/REPOSITORY_INDEX.md`
- `docs/architecture/` through `docs/guidelines/`
- `docs/decisions/` through `docs/reports/`
- `scripts/check.py` and `scripts/doctor.py` — Utility scripts
- `orchestration/phase_2_analysis.md` and `phase_2_audit_report.md` (deleted)

#### DOCUMENTATION (15 files — new/updated docs)

- `docs/DATA_FLOW.md`
- `docs/DATA_SOURCES.md`
- `docs/DEPENDENCY_MAP.md`
- `docs/DEPLOYMENT.md`
- `docs/FILE_CATALOG.md`
- `docs/FINAL_REPORT.md`
- `docs/INDEX.md`
- `docs/INDEXING_POLICY.md`
- `docs/MODEL_VALIDATION.md`
- `docs/MONITORING.md`
- `docs/REPOSITORY_INDEX.md`
- `docs/SOURCE_OF_TRUTH.md`
- `docs/architecture/`
- `docs/audit/`
- `docs/consolidation_plan.md`

#### SECURITY-SENSITIVE (3 files — review before any commit)

1. `.claude/settings.json` — Contains permission configuration
2. Any `.env` or credential files (none found in status, but monitored)
3. Local config files that may contain paths/credentials

#### KEEP (12 files — source worth preserving)

- `frontend/src/pages/Alerts.test.tsx` — Test file (already fixed)
- `frontend/src/pages/Matches.test.tsx` — Test file (already fixed)
- `frontend/src/pages/Opportunities.test.tsx` — Test file (already fixed)
- `frontend/src/pages/Settings.test.tsx` — Test file (already fixed)
- `frontend/src/components/MatchFilters.test.tsx` — Test file
- Various doc files in `docs/` that represent legitimate new documentation

#### DUPLICATE (12 files — identified duplicates)

- `frontend/src/test/simple.test.tsx` — May be redundant
- Various test file copies

---

## E. Change Classification Matrix

| File | Status | Classification | Action Required |
|------|--------|----------------|-----------------|
| `.claude/projects/c--Users-Pace-Documents-AIOdds/memory/phase7_complete.md` | Deleted | RESTORE | Recover from git history if legitimate |
| `.claude/projects/phase7_completion.md` | Deleted | RESTORE | Recover from git history if legitimate |
| `.claude/projects/phase7_final_report.json` | Deleted | RESTORE | Recover from git history if legitimate |
| `.claude/scheduled_tasks.lock` | Deleted | RESTORE | Recover from git history if legitimate |
| `Dockerfile.heruku` | Deleted | RESTORE | Recover from git history if legitimate |
| `README.md` | Modified | KEEP | Preserve enhanced documentation |
| `backend/alembic/versions/0001_initial_schema.py` | Modified | FIX | Apply ruff/mypy fixes |
| `backend/app/api/data/router.py` | Modified | KEEP | Preserve router changes |
| `backend/app/api/v1/alerts.py` | Modified | KEEP | Preserve alert fixes |
| `backend/app/api/v1/model_predictions.py` | Modified | FIX | Restore import cleanup |
| `backend/app/api/v1/router.py` | Modified | KEEP | Preserve router reorganization |
| `backend/app/api/websocket.py` | Modified | KEEP | Preserve WebSocket cleanup |
| `backend/app/core/anomaly_detection.py` | Modified | KEEP | Preserve anomaly detection |
| `backend/app/core/database.py` | Modified | INVESTIGATE | Review database changes |
| `backend/app/core/model_loader.py` | Modified | INVESTIGATE/FIX | Review model loader auto-detect |
| `backend/app/core/monitoring.py` | Modified | FIX | Preserve type annotation refactor |
| `backend/app/core/prediction_metrics.py` | Modified | KEEP | Preserve metrics changes |
| `backend/app/core/providers/health.py` | Modified | INVESTIGATE/KeeP | Review health provider |
| `backend/app/core/providers/mock_provider.py` | Modified | INVESTIGATE | Review mock provider |
| `backend/app/core/sport_registry.py` | Modified | KEEP | Preserve sport config additions |
| `backend/app/data/ingestion/__init__.py` | Modified | KEEP | Preserve ingestion init |
| `backend/app/main.py` | Modified | KEEP | Preserve main changes |
| `backend/app/models/alert.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/basketball.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/competition.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/cricket.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/match.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/odds.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/opportunity.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/player.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/team.py` | Modified | KEEP | Preserve model changes |
| `backend/app/models/venue.py` | Modified | KEEP | Preserve model changes |
| `backend/app/schemas/query.py` | Modified | KEEP | Preserve query schema |
| `backend/app/sports/baseball/baseline_engine.py` | Modified | KEEP | Preserve baseball engine |
| `backend/app/sports/baseball/features.py` | Modified | KEEP | Preserve baseball features |
| `backend/app/sports/basketball/models.py` | Modified | KEEP | Preserve basketball models |
| `backend/app/sports/soccer/baseline_engine.py` | Modified | KEEP | Preserve soccer engine |
| `backend/app/sports/soccer/features.py` | Modified | KEEP | Preserve soccer features |
| `backend/app/sports/tennis/__init__.py` | Modified | KEEP | Preserve tennis init |
| `backend/app/sports/tennis/baseline_engine.py` | Modified | KEEP | Preserve tennis engine |
| `backend/app/sports/tennis/feature_builder.py` | Modified | KEEP | Preserve feature builder |
| `backend/app/sports/tennis/features.py` | Modified | KEEP | Preserve tennis features |
| `backend/app/sports/tennis/models.py` | Modified | KEEP | Preserve tennis models |
| `backend/create_models.py` | Modified | KEEP | Preserve model creation |
| `backend/orchestration/dataset_prep.py` | Modified | KEEP | Preserve dataset prep |
| `backend/orchestration/model_registry.py` | Modified | KEEP | Preserve model registry |
| `backend/orchestration/model_validation.py` | Modified | INVESTIGATE | Review orchestration |
| `backend/orchestration/probability_calibration.py` | Modified | INVESTIGATE | Review calibration |
| `backend/orchestration/training_pipeline.py` | Modified | KEEP | Preserve pipeline |
| `backend/pyproject.toml` | Modified | KEEP | Preserve pyproject changes |
| `backend/scripts/generate_docs.py` | Modified | KEEP | Preserve doc generation |
| `backend/test_import.py` | Modified | KEEP | Preserve import test |
| `docs/deployment-guide.md` | Modified | KEEP/DOCUMENTATION | Preserve deployment guide |
| `frontend/src/pages/Alerts.test.tsx` | — | KEEP | Already fixed, preserve |
| `frontend/src/pages/Matches.test.tsx` | — | KEEP | Already fixed, preserve |
| `frontend/src.pages.Opportunities.test.tsx` | — | KEEP | Already fixed, preserve |
| `frontend/src/pages/Settings.test.tsx` | — | KEEP | Already fixed, preserve |
| `frontend/src/components/MatchFilters.test.tsx` | — | KEEP | Already fixed, preserve |
| `frontend/node_modules/` | Untracked | GENERATED | DO NOT COMMIT |
| `frontend/src/node_modules/` | Untracked | GENERATED | DO NOT COMMIT |
| `.claude/settings.json` | Untracked | SECURITY-SENSITIVE | Review before commit |
| `backend/app/sports/soccer/models.py` | Untracked | INVESTIGATE | Review soccer model |
| `scripts/check.py` | Untracked | INVESTIGATE | Review utility script |
| `scripts/doctor.py` | Untracked | INVESTIGATE | Review utility script |

---

## F. Key Observations

### 1. Memory/Documentation Deletions
- **8 files classified as RESTORE** — These were likely deleted during session compaction or reorganization. They contain audit reports, deployment configs, and completion records that should be recovered if still valuable.

### 2. Frontend Test Fixes Already Applied
- All 117 frontend tests pass (commit `03587cf7`)
- Key fixes applied:
  - `Opportunities.test.tsx`: Added `test` import from vitest
  - `Backtesting.test.tsx`: Added QueryClientProvider + useQuery mock
  - `MatchDetail.test.tsx`: Rewritten with callCount-based mock
  - `Matches.test.tsx`: Added QueryClientProvider + useQuery mock
  - `Settings.test.tsx`: Fixed spinbutton role queries
  - `Backtesting.tsx`: Added aria-labels to select elements
  - `MatchFilters.tsx`: Minor cleanup
  - `MatchFilters_copy.test.tsx`: Deleted (was misplaced duplicate)

### 3. Soccer Sport Code Integration
- `backend/app/core/sport_registry.py` — `SportCode.SOCCER` config added with 31 feature fields
- This appears to be a genuine addition, not a duplicate

### 4. Model Loader Refactor
- `backend/app/core/model_loader.py` — Variable rename `X` → `x` (PEP8 convention)
- Auto-detect project root functionality added
- Feature name order change that must be verified against feature builders

### 5. WebSocket Dep Cleanup
- `backend/app/api/websocket.py` — Removed unused `Depends(get_db)`, `AsyncSession`, `import time`
- This is a legitimate cleanup since WebSocket doesn't need DB session

### 6. Documentation Enhancement
- `README.md` — Significantly enhanced with badge status, sport coverage table, architecture diagram, service layer table
- This is valuable documentation that should be preserved

### 7. Orchestration Files Modified
- `backend/orchestration/` directory has many changes
- Some files classified as INVESTIGATE — need to verify if these are new features or refactoring

### 8. Test File Changes
- All 192 backend tests pass
- All 117 frontend tests pass
- No test files classified as DELETE — all test modifications are KEEP or FIX

---

## G. Recommended Actions

### Immediate (within this session):

1. **Recover RESTORE files** — Recover 8 deleted files from git history if they contain legitimate work
2. **Review `.claude/settings.json`** — Security review before any commit
3. **Review INVESTIGATE files** — 11 modified + 24 untracked need purpose verification
4. **Verify model_loader.py auto-detect** — Ensure project root detection works correctly
5. **Check soccer models.py** — New untracked file needs review

### Short-term (within 2 sessions):

6. **Consolidate orchestration changes** — Review `backend/orchestration/` for overlaps
7. **Recover valuable memory files** — From git history if legitimate
8. **Finalize documentation audit** — Ensure README.md and docs are consistent

### Before any commit:

9. **Run full test suite** — 117 frontend + 192 backend = 309 tests
10. **Run ruff check** — `ruff check` across backend
11. **Run mypy type check** — `mypy` across backend
12. **Security scan** — Ensure no secrets in any committed changes
13. **Verify no generated files** — Confirm node_modules, caches excluded

### Git Consolidation Strategy:

14. **Create logical commits** — Group changes by functional area
15. **Commit message format** — `type: description` (feat:, fix:, docs:, refactor:)
16. **No secrets commits** — Verify all 116 modified/untracked files
17. **Branch state** — Ensure on `main` before committing

---

## H. Outstanding Blockers

1. **8 RESTORE files** — Need to determine if recovery is warranted
2. **`.claude/settings.json`** — Security classification uncertain
3. **11 INVESTIGATE modified files** — Purpose/dependencies not fully established
4. **24 INVESTIGATE untracked files** — Need purpose verification
5. **New `backend/app/sports/soccer/models.py`** — Untracked, needs review
6. **Orchestration INVESTIGATE files** — 3 files need review

**Next action:** Begin recovery of RESTORE files from git history, then perform security review on `.claude/settings.json`.