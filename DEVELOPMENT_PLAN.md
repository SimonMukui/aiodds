# AIOdds Development Plan

**Project:** AIOdds — Multi-Sport Sports Intelligence Platform  
**Current Phase:** PHASE 4 (Feature Engineering) → Transitioning to PHASE 5 (Model Development)  
**Date:** 2026-12-19  
**Status:** Architecture analysis complete; detailed implementation plan follows

---

## Executive Summary

AIOdds is a production-ready multi-sport analytics platform supporting **volleyball**, **basketball**, and **cricket**. The codebase has completed:
- ✅ **Phases 1-4**: Discovery, Architecture Foundation, Data Acquisition, Feature Engineering
- ✅ **Stage 7.4**: Model Serving Infrastructure (unified baseline logistic regression for all 3 sports)
- ✅ **CI/CD Pipeline**: Multi-platform deployment (Heroku, Railway, Fly.io) with model artifact extraction

**Current Focus:** Complete Phase 5 (Model Development), Phase 6 (Prediction Engine), Phase 7 (Odds Intelligence), and Phase 8+ (Live Intelligence, API, Frontend, QA, Deployment Readiness).

---

## 1. Priority-Ordered Task List with Effort Estimates

### Critical Path (Blocking Subsequent Phases)

| # | Task | Phase | Effort | Priority | Dependencies |
|---|------|-------|--------|----------|--------------|
| 1 | Fix 54 test/lint issues (pytest-asyncio, deprecations, type hints) | 4.5 | 16h | 🔴 CRITICAL | None — blocks all testing |
| 2 | Complete Phase 5: Dataset Preparation & Training Pipelines | 5 | 40h | 🔴 CRITICAL | Task 1 |
| 3 | Implement Probability Calibration (Isotonic/PAV) | 5.2 | 16h | 🔴 CRITICAL | Task 2 |
| 4 | Model Validation & Backtesting Framework | 5.3 | 24h | 🔴 CRITICAL | Task 3 |
| 5 | Model Versioning & Registry Enhancement | 5.4 | 12h | 🔴 CRITICAL | Task 4 |

### High Priority (Core Prediction Engine)

| # | Task | Phase | Effort | Priority | Dependencies |
|---|------|-------|--------|----------|--------------|
| 6 | Phase 6: Prediction Engine — Match Outcome Probabilities | 6.1 | 32h | 🟠 HIGH | Task 5 |
| 7 | Sport-Specific Inference Pipelines | 6.2 | 24h | 🟠 HIGH | Task 6 |
| 8 | Confidence & Uncertainty Estimation | 6.3 | 16h | 🟠 HIGH | Task 7 |
| 9 | Prediction Persistence & Caching (Redis) | 6.4 | 12h | 🟠 HIGH | Task 8 |

### High Priority (Odds Intelligence)

| # | Task | Phase | Effort | Priority | Dependencies |
|---|------|-------|--------|----------|--------------|
| 10 | Phase 7: Odds Ingestion & Normalization | 7.1 | 24h | 🟠 HIGH | Task 5 |
| 11 | Implied Probability Calculation & Market Comparison | 7.2 | 16h | 🟠 HIGH | Task 10 |
| 12 | Value Estimation & Edge Detection | 7.3 | 20h | 🟠 HIGH | Task 11 |
| 13 | Odds Movement Tracking & Alerts | 7.4 | 16h | 🟠 HIGH | Task 12 |

### Medium Priority (Live Intelligence)

| # | Task | Phase | Effort | Priority | Dependencies |
|---|------|-------|--------|----------|--------------|
| 14 | Phase 8: Live Match Monitoring & Event Ingestion | 8.1 | 32h | 🟡 MEDIUM | Task 6, Task 10 |
| 15 | Dynamic Probability Recalculation | 8.2 | 24h | 🟡 MEDIUM | Task 14 |
| 16 | Alert Generation & Deduplication | 8.3 | 16h | 🟡 MEDIUM | Task 14 |

### Medium Priority (Backend API & Frontend)

| # | Task | Phase | Effort | Priority | Dependencies |
|---|------|-------|--------|----------|--------------|
| 17 | Phase 9: API Contracts & Service Implementation | 9.1 | 40h | 🟡 MEDIUM | Task 6, Task 12 |
| 18 | Authentication & Authorization (JWT/OAuth) | 9.2 | 24h | 🟡 MEDIUM | Task 17 |
| 19 | Background Processing (Celery) & Scheduling | 9.3 | 20h | 🟡 MEDIUM | Task 17 |
| 20 | Phase 10: Frontend Dashboard & Match Analysis | 10.1 | 48h | 🟡 MEDIUM | Task 17 |
| 21 | Sport Navigation & Live Intelligence UI | 10.2 | 32h | 🟡 MEDIUM | Task 20 |

### Lower Priority (QA & Deployment Readiness)

| # | Task | Phase | Effort | Priority | Dependencies |
|---|------|-------|--------|----------|--------------|
| 22 | Phase 11: Comprehensive Test Suite (Unit, Integration, E2E) | 11 | 40h | 🟢 LOW | Task 1-21 |
| 23 | Phase 12: Deployment Readiness & Monitoring | 12 | 24h | 🟢 LOW | Task 22 |
| 24 | Phase 13: Operational Documentation & Runbooks | 13 | 16h | 🟢 LOW | Task 23 |

---

## 2. Implementation Approach for Each Task

### Task 1: Fix 54 Test/Lint Issues (CRITICAL - 16h)

**Approach:** Systematic fix following FIX_54_WORKFLOW.md

| Sub-task | File | Fix | Time |
|----------|------|-----|------|
| 1.1 | `backend/tests/conftest.py:199` | `@pytest.fixture` → `@pytest_asyncio.fixture` on `test_engine` | 2h |
| 1.2 | `backend/tests/unit/test_volleyball_features.py:100-101` | `datetime.utcnow()` → `datetime.now(timezone.utc)` | 1h |
| 1.3 | `backend/tests/conftest.py:199` | Same datetime fix | 1h |
| 1.4 | `backend/app/models/match.py` | Add `overlaps="match_participants_as_coach"` to SQLAlchemy relationship | 1h |
| 1.5 | `backend/app/analysis/basketball/baseline_engine.py` | Remove 6 unused imports; add type annotation for `model_loader`; update `List/Dict` → `list/dict` | 2h |
| 1.6 | `backend/app/analysis/cricket/baseline_engine.py` | Same cleanup as basketball | 2h |
| 1.7 | `backend/app/core/model_loader.py` | Remove unused `SportCode` import | 0.5h |
| 1.8 | **Validation** | Run `ruff check .`, `mypy app`, `pytest tests/` | 6h |

**Acceptance:** All 36 API tests pass; ruff/mypy clean; pytest passes with coverage.

---

### Task 2: Phase 5 — Dataset Preparation & Training Pipelines (40h)

**Approach:** Build on existing orchestration modules

| Component | Files to Create/Modify | Details |
|-----------|------------------------|---------|
| **2.1 Chronological Splitter** | `orchestration/dataset_prep.py` (enhance) | `chronologic_split(df, train=0.7, val=0.15, test=0.15)` with date column; match-level isolation |
| **2.2 Format-Stratified Splitter (Cricket)** | `orchestration/dataset_prep.py` (new) | `stratified_split_by_format(df, format_col='format_type')` preserving T20/ODI/Test ratios |
| **2.3 Feature Preprocessing Pipeline** | `orchestration/training_pipeline.py` (new) | `ColumnTransformer` with StandardScaler (numeric), OneHotEncoder (categorical); fit on train only |
| **2.4 Training Orchestrator** | `orchestration/training_pipeline.py` (new) | `TrainingPipeline` class: load data → split → preprocess → train → evaluate → persist |
| **2.5 Model Persistence** | `orchestration/model_registry.py` (enhance) | Save: model.pkl, preprocessor.pkl, feature_schema.json, metrics.json, training_provenance.json |
| **2.6 Sport-Specific Training Scripts** | `scripts/train_{volleyball,basketball,cricket}.py` | Config-driven training with Optuna hyperparameter search (100 trials) |

**Key Constraints:**
- No future data leakage: all transformers fitted on train partition only
- Chronological ordering: train < val < test by match date
- Match-level isolation: no match appears in multiple partitions
- Reproducible seeds via `training_config.set_seed()`

**Deliverables:** Trained baseline models for all 3 sports with >55% accuracy on test sets.

---

### Task 3: Probability Calibration (16h)

**Approach:** Implement in `orchestration/probability_calibration.py`

| Sub-task | Implementation |
|----------|----------------|
| 3.1 | `IsotonicCalibrator` class using sklearn's `IsotonicRegression` |
| 3.2 | `PAVACalibrator` fallback (Pool Adjacent Violators Algorithm) for environments without sklearn |
| 3.3 | `CalibrationEvaluator`: ECE (Expected Calibration Error), reliability diagrams, Brier score decomposition |
| 3.4 | Integration: `BaselineModel.calibrate(calibration_data)` method in all 3 sport engines |
| 3.5 | Persist calibration models alongside base models in registry |

**Calibration Flow:**
```
Raw Model → Calibration Set (held-out val) → Isotonic/PAVA → Calibrated Probabilities → ECE < 0.05 target
```

---

### Task 4: Model Validation & Backtesting (24h)

**Approach:** Expand `orchestration/model_validation.py`

| Validation Type | Implementation |
|-----------------|----------------|
| **Walk-Forward Validation** | Rolling origin: train on [t₀, tᵢ], validate on [tᵢ₊₁, tᵢ₊ₖ]; repeat |
| **Temporal Stability** | Metric drift detection: accuracy/ROC AUC/Brier over rolling windows |
| **Format-Specific (Cricket)** | Independent evaluation per format; never aggregate ROC AUC |
| **Pre-Match vs Live** | Separate metric reports for pre-match (defaults) vs live (full features) |
| **Calibration Validation** | ECE on test set; reliability diagram with 10 bins |
| **Adversarial Checks** | Feature permutation importance; SHAP values for top features |

**Outputs:** Validation reports per sport per format; backtest results JSON.

---

### Task 5: Model Versioning & Registry Enhancement (12h)

**Approach:** Extend `orchestration/model_registry.py`

| Feature | Implementation |
|---------|----------------|
| **Semantic Versioning** | `v{major}.{minor}.{patch}` — major=breaking API, minor=new features, patch=bugfix |
| **Model Lineage** | Track: parent_model_id, training_data_hash, code_commit, hyperparameters |
| **Deployment Gates** | Automated criteria: test_acc > 0.55, ECE < 0.05, ROC_AUC > 0.6 |
| **Rollback Support** | `registry.rollback(sport, target_version)` with checksum verification |
| **A/B Testing Framework** | Traffic split % per model version; metrics comparison dashboard |

---

### Task 6: Phase 6 — Prediction Engine (32h)

**Approach:** Build unified prediction service in `app/services/prediction_service.py`

| Component | Implementation |
|-----------|----------------|
| **6.1 Pre-Match Predictor** | `predict_pre_match(sport, match_id, features)` → probability + confidence interval |
| **6.2 Live Predictor** | `predict_live(sport, match_id, live_state)` → dynamic recalculation with momentum |
| **6.3 Sport Factory** | `get_predictor(sport)` → returns sport-specific predictor (Strategy pattern) |
| **6.4 Feature Assembly** | `assemble_features(match_id, sport, live_data)` merges static + live features |
| **6.5 Ensemble Support** | Framework for future: `EnsemblePredictor` combining baseline + XGBoost + NN |

**Output Schema:**
```json
{
  "match_id": "uuid",
  "sport": "basketball",
  "prediction_type": "pre_match|live",
  "home_win_probability": 0.62,
  "away_win_probability": 0.38,
  "confidence": 0.75,
  "model_version": "basketball-baseline-logistic-v1",
  "features_used": 35,
  "timestamp": "ISO8601"
}
```

---

### Task 7: Sport-Specific Inference Pipelines (24h)

| Sport | Special Handling |
|-------|------------------|
| **Basketball** | Quarter-aware features; overtime handling; pace-adjusted metrics |
| **Cricket** | Format-stratified (T20/ODI/Test); innings-aware; required_run_rate dynamics |
| **Volleyball** | Set-aware (best-of-3/5); serve_count critical; momentum per 5/10 points |

Each sport gets: `InferencePipeline` class with `predict()`, `update_live()`, `get_feature_importance()`.

---

### Task 8: Confidence & Uncertainty Estimation (16h)

**Approach:**
- **Epistemic Uncertainty:** Monte Carlo Dropout (for future NN models) / Bootstrap ensembles
- **Aleatoric Uncertainty:** Prediction intervals from calibration residuals
- **Confidence Score:** `1 - ECE - entropy(probabilities)` normalized to [0,1]
- **Output:** `confidence`, `uncertainty_epistemic`, `uncertainty_aleatoric`, `prediction_interval_95`

---

### Task 9: Prediction Persistence & Caching (12h)

**Approach:**
- **Redis Cache:** TTL-based caching (pre-match: 1h; live: 30s)
- **PostgreSQL Persistence:** `predictions` table with full audit trail
- **Cache Invalidation:** On live state update, model version change, or manual trigger
- **Deduplication:** Composite key `(match_id, sport, model_version, prediction_type)`

---

### Task 10: Phase 7 — Odds Ingestion & Normalization (24h)

**Approach:** Extend `app/data/ingestion/odds.py` and providers

| Component | Implementation |
|-----------|----------------|
| **7.1 Provider Abstraction** | `OddsProvider` interface: `fetch_odds(sport, match_id)` → normalized odds |
| **7.2 Normalization** | Convert all formats (decimal, american, fractional) → implied probability |
| **7.3 Vig Removal** | `remove_vig(implied_probs)` → fair probabilities (Shin method or proportional) |
| **7.4 Multi-Book Aggregation** | Best odds per outcome; market consensus; spread detection |
| **7.5 Freshness Tracking** | `last_updated` timestamp; staleness threshold (5 min live, 1h pre-match) |

**Supported Bookmakers:** The Odds API, SportMonks, Pinnacle (via provider plugins).

---

### Task 11: Implied Probability & Market Comparison (16h)

| Feature | Implementation |
|---------|----------------|
| **Implied Probability** | `1 / decimal_odds` for each outcome; sum > 1.0 indicates vig |
| **Market Consensus** | Median/variance across bookmakers per outcome |
| **Line Movement** | Track opening → current; detect steam moves (>2% shift in 5 min) |
| **Arbitrage Detection** | Cross-bookmaker surebet identification (sum(1/odds) < 1) |

---

### Task 12: Value Estimation & Edge Detection (20h)

**Approach:** Core betting intelligence in `app/analysis/value_estimation.py`

| Algorithm | Formula |
|-----------|---------|
| **Kelly Criterion** | `f* = (bp - q) / b` where `p` = model prob, `q = 1-p`, `b` = decimal_odds - 1 |
| **Expected Value** | `EV = p × (odds - 1) - (1 - p)` |
| **Edge** | `model_prob - implied_prob` (positive = value bet) |
| **Confidence-Adjusted Kelly** | `f* × confidence_score` to account for model uncertainty |

**Output:** `ValueSignal` with `bet_recommendation`, `stake_fraction`, `expected_value`, `risk_level`.

---

### Task 13: Odds Movement Tracking & Alerts (16h)

| Component | Implementation |
|-----------|----------------|
| **Movement Tracker** | Time-series of odds per match per bookmaker; compute velocity/acceleration |
| **Alert Engine** | Rules: `edge > 3%`, `movement > 5% in 10min`, `new_bookmaker_available` |
| **Deduplication** | Sliding window (5 min); group by match + alert type |
| **Delivery** | WebSocket push to frontend; email/Telegram webhook |

---

### Task 14: Phase 8 — Live Match Monitoring (32h)

**Approach:** Build on existing WebSocket infrastructure (`app/api/websocket.py`)

| Component | Implementation |
|-----------|----------------|
| **14.1 Event Ingestion** | Normalize provider events → internal `MatchEvent` schema |
| **14.2 State Machine** | `MatchState` per sport: pre_match → in_play → set_complete → match_complete |
| **14.3 Delta Updates** | Compute minimal feature diff; trigger re-prediction only on significant change |
| **14.4 Recovery** | Checkpoint match state every 30s; replay from last checkpoint on restart |
| **14.5 Deduplication** | Event ID + timestamp + provider deduplication; idempotent processing |

---

### Task 15: Dynamic Probability Recalculation (24h)

| Feature | Implementation |
|---------|----------------|
| **Trigger-Based** | Recalculate on: score change, momentum shift > threshold, pressure index > 0.8 |
| **Incremental Features** | Update rolling stats (last 5/10 possessions/overs/points) without full recompute |
| **Latency Target** | < 200ms from event ingestion to updated prediction |
| **Versioned Predictions** | Each recalculation stores new prediction with `parent_prediction_id` |

---

### Task 16: Alert Generation & Deduplication (16h)

| Alert Type | Trigger |
|------------|---------|
| **Value Alert** | New edge > threshold detected |
| **Momentum Alert** | Team momentum shifts > 2σ |
| **Pressure Alert** | Set/match point reached |
| **Odds Movement** | Line moves > 3% in 5 min |
| **Model Disagreement** | Live model vs pre-match diverge > 15% |

**Deduplication:** Composite key `(match_id, alert_type, severity)` with 5-min sliding window.

---

### Task 17: Phase 9 — API Contracts & Service Implementation (40h)

**API Endpoints (REST + WebSocket):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/predictions/{sport}/{match_id}` | GET | Pre-match prediction |
| `/api/v1/predictions/{sport}/{match_id}/live` | GET | Live prediction (with optional `?since=timestamp`) |
| `/api/v1/predictions/{sport}/{match_id}/history` | GET | Prediction version history |
| `/api/v1/odds/{sport}/{match_id}` | GET | Aggregated odds + implied probs |
| `/api/v1/value/{sport}/{match_id}` | GET | Value signals + Kelly stakes |
| `/api/v1/alerts` | GET | Filtered alert feed |
| `/api/v1/models/{sport}` | GET | Model registry info |
| `/api/v1/health/full` | GET | Deep health check |
| `/ws/live/{sport}/{match_id}` | WS | Real-time prediction updates |

**Implementation:** FastAPI routers in `app/api/v1/`; Pydantic schemas in `app/schemas/`; dependency injection for services.

---

### Task 18: Authentication & Authorization (24h)

| Feature | Implementation |
|---------|----------------|
| **JWT Access Tokens** | 15-min expiry; RS256 signing; refresh token rotation |
| **API Keys** | For programmatic access; scoped permissions (read:predictions, read:odds, write:alerts) |
| **Role-Based Access** | `viewer` (read), `analyst` (read + value), `admin` (full) |
| **Rate Limiting** | Token bucket: 100 req/min (authenticated), 20 req/min (anonymous) |
| **Audit Log** | All prediction/odds/value requests logged with user_id |

---

### Task 19: Background Processing & Scheduling (20h)

| Component | Implementation |
|-----------|----------------|
| **Celery Workers** | `worker.predictions` (inference), `worker.odds` (ingestion), `worker.alerts` (generation) |
| **Celery Beat (Cron)** | Odds fetch: every 5 min (live), 1h (pre-match); Model retrain: daily 03:00 UTC |
| **Task Priorities** | High: live predictions; Medium: odds fetch; Low: backfill, reports |
| **Monitoring** | Flower dashboard; task success/failure rates; queue depth alerts |
| **Idempotency** | All tasks use `task_id` deduplication; retry with exponential backoff |

---

### Task 20: Phase 10 — Frontend Dashboard (48h)

**Tech Stack:** React 18 + TypeScript + Vite + TanStack Query + Zustand + Recharts + Tailwind

| Page/Component | Features |
|----------------|----------|
| **Dashboard** | Overview: active matches, top value bets, model performance |
| **Sport Navigator** | Tabbed: Volleyball / Basketball / Cricket |
| **Match List** | Filterable table: date, competition, status, prediction, edge |
| **Match Analysis** | Feature breakdown, probability gauge, odds comparison, momentum chart |
| **Live View** | Real-time WebSocket updates; event timeline; dynamic probability chart |
| **Value Bets** | Filterable list: edge %, Kelly stake, confidence, bookmaker |
| **Alerts Panel** | Real-time toast + history; filter by sport/severity |
| **Model Insights** | Feature importance, calibration curves, backtest results |

**State Management:** TanStack Query for server state; Zustand for UI state (filters, selected match).

---

### Task 21: Sport Navigation & Live Intelligence UI (32h)

| Feature | Implementation |
|---------|----------------|
| **Sport-Specific Views** | Cricket: innings selector, required run rate gauge; Basketball: quarter timer, pace chart; Volleyball: set score, serve tracker |
| **Live Probability Chart** | Recharts area chart with confidence bands; updates via WebSocket |
| **Event Timeline** | Vertical timeline with event markers (points, wickets, timeouts) |
| **Odds Movement** | Sparkline per bookmaker; highlight best line |
| **Notifications** | Browser push API + in-app toast; user preferences |

---

### Task 22: Comprehensive Test Suite (40h)

| Test Type | Target | Tools |
|-----------|--------|-------|
| **Unit Tests** | 90% coverage on `app/core`, `app/analysis`, `orchestration` | pytest, pytest-asyncio, hypothesis |
| **Integration Tests** | API endpoints, DB operations, provider mocks | pytest, httpx, testcontainers |
| **E2E Tests** | Critical user flows: prediction → value → alert | Playwright |
| **Contract Tests** | Schema validation for all API responses | schemathesis |
| **Performance Tests** | <200ms p95 prediction latency; 1000 req/s throughput | locust |
| **Security Tests** | SQL injection, XSS, auth bypass, rate limit | bandit, OWASP ZAP |

---

### Task 23: Deployment Readiness & Monitoring (24h)

| Area | Implementation |
|------|----------------|
| **Infrastructure as Code** | Terraform modules for Heroku/Railway/Fly.io; Doppler for secrets |
| **Health Checks** | `/health/full` → DB, Redis, Model Registry, Providers |
| **Metrics** | Prometheus: `prediction_latency`, `model_accuracy`, `odds_freshness`, `queue_depth` |
| **Alerting** | PagerDuty/Slack: error rate >1%, latency p95>2s, model loading failure, DB pool exhausted |
| **Logging** | Structured JSON; correlation IDs; log aggregation (Loki/Grafana) |
| **Backup/Recovery** | Neon instant restore; automated schema migration verification |

---

### Task 24: Operational Documentation & Runbooks (16h)

| Document | Content |
|----------|---------|
| **Runbook: Model Deployment** | Version promotion, rollback, A/B traffic split |
| **Runbook: Incident Response** | Common alerts, diagnosis steps, escalation |
| **Runbook: Provider Outage** | Fallback providers, mock mode activation |
| **Architecture Decision Records** | ADR log for all major technical decisions |
| **Onboarding Guide** | Local dev setup, testing, deployment |

---

## 3. Testing Strategy

### Test Pyramid Distribution

```
                    E2E Tests (5%)
                   /              \
              Integration Tests (15%)
             /                      \
         Unit Tests (80%)
```

### Test Organization

```
backend/tests/
├── unit/
│   ├── test_model_loader.py          # Model loading, caching, prediction
│   ├── test_feature_builders/        # Per-sport feature validation
│   ├── test_calibration.py           # Isotonic/PAVA calibration
│   ├── test_value_estimation.py      # Kelly, EV, edge calculations
│   └── test_prediction_service.py    # Core prediction logic
├── integration/
│   ├── test_api_predictions.py       # REST endpoints
│   ├── test_api_odds.py              # Odds ingestion endpoints
│   ├── test_api_value.py             # Value signal endpoints
│   ├── test_database.py              # Alembic migrations, queries
│   ├── test_providers.py             # Mock + real provider integration
│   └── test_celery_tasks.py          # Background job execution
├── e2e/
│   ├── test_prediction_flow.py       # User: view match → see prediction → track live
│   ├── test_value_bet_flow.py        # User: find value → place alert → receive notification
│   └── test_model_promotion.py       # Admin: promote model → verify deployment
├── performance/
│   ├── test_prediction_latency.py    # Load test inference endpoint
│   ├── test_odds_ingestion.py        # High-frequency odds fetch
│   └── test_websocket_concurrency.py # 1000 concurrent live connections
├── security/
│   ├── test_auth.py                  # JWT, API keys, RBAC
│   ├── test_injection.py             # SQL, NoSQL, command injection
│   └── test_rate_limiting.py         # Token bucket enforcement
└── conftest.py                       # Shared fixtures, async engine, mock providers
```

### Quality Gates (CI Pipeline)

| Gate | Threshold | Action on Fail |
|------|-----------|----------------|
| **Lint (ruff)** | 0 errors, 0 warnings | Block merge |
| **Type Check (mypy)** | 0 errors | Block merge |
| **Unit Tests** | ≥90% coverage, 0 failures | Block merge |
| **Integration Tests** | 0 failures | Block merge |
| **Security Scan** | 0 high/critical | Block merge |
| **Performance** | p95 < 200ms (prediction) | Warn only |
| **Contract Tests** | 0 schema violations | Block merge |

### Test Data Strategy

- **Fixtures:** `tests/fixtures/` — minimal JSON for each sport (pre-match, live, completed)
- **Factories:** `tests/factories.py` — `MatchFactory`, `OddsFactory`, `PredictionFactory` using factory_boy
- **Mock Providers:** Deterministic mock providers in `tests/mocks/` for consistent integration tests
- **Test Database:** Neon branch-per-PR with schema-only branching; seeded via `alembic upgrade head` + fixture data

---

## 4. Deployment Considerations

### Environment Parity Matrix

| Component | Local (Docker Compose) | Staging (Railway) | Production (Fly.io/Heroku) |
|-----------|------------------------|-------------------|----------------------------|
| **PostgreSQL** | Local container | Neon branch | Neon main branch |
| **Redis** | Local container | Railway Redis | Fly.io Redis / Heroku Redis |
| **Container Registry** | Local daemon | GHCR | GHCR |
| **Secrets** | `.env` file | Railway Env Vars | Fly.io Secrets / Heroku Config |
| **Domains** | `localhost` | `staging.aiodds.app` | `aiodds.app` |
| **Scaling** | Manual `docker-compose scale` | Railway auto-scale | Fly.io auto-scale / Heroku dynos |

### Deployment Pipeline Stages

```
┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│   COMMIT    │──▶│   CI TESTS  │──▶│  BUILD IMG  │──▶│  DEPLOY     │
│  (main)     │   │  (lint,     │   │  (multi-    │   │  (staging   │
│             │   │  test,      │   │  platform)  │   │   → prod)   │
└─────────────┘   └─────────────┘   └─────────────┘   └─────────────┘
       │                │                │                │
       ▼                ▼                ▼                ▼
  Pre-commit       Coverage ≥90%    GHCR push       Health checks
  hooks run        E2E pass         Tag: sha,       Smoke tests
                                                                │
                                         ┌──────────────────────┘
                                         ▼
                                  ┌─────────────┐
                                  │  MONITOR    │
                                  │ (metrics,   │
                                  │  alerts,    │
                                  │  logs)      │
                                  └─────────────┘
```

### Platform-Specific Configurations

**Heroku (`heroku.yml`):**
```yaml
build:
  docker:
    web: backend/Dockerfile
    worker: backend/Dockerfile.worker
run:
  web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
  worker: celery -A app.workers.celery worker --loglevel=info
  beat: celery -A app.workers.celery beat --loglevel=info
```

**Fly.io (`fly.toml`):**
```toml
app = "aiodds"
primary_region = "iad"
[build]
  dockerfile = "backend/Dockerfile"
[http_service]
  internal_port = 8000
  force_https = true
[processes]
  web = "uvicorn app.main:app --host 0.0.0.0 --port 8000"
  worker = "celery -A app.workers.celery worker --loglevel=info"
  beat = "celery -A app.workers.celery beat --loglevel=info"
```

**Railway (`railway.toml`):**
```toml
[build]
  builder = "dockerfile"
  dockerfilePath = "backend/Dockerfile"
[deploy]
  healthcheckPath = "/health/full"
  healthcheckTimeout = 300
  restartPolicyType = "on_failure"
  restartPolicyMaxRetries = 3
```

### Rollback Strategy

| Trigger | Action | Automation |
|---------|--------|------------|
| Health check failure > 30s | Deploy previous image tag | Automated (GitHub Actions) |
| 5xx error rate > 5% for 2 min | Rollback model version + image | Semi-automated (requires approval) |
| Model ECE > 0.1 on live traffic | Switch to previous model version | Automated (model registry gate) |
| Manual trigger | `flyctl rollback` / `heroku rollback` / Railway dashboard | Manual |

### Scaling Targets

| Service | Baseline | Peak | Auto-scale Trigger |
|---------|----------|------|-------------------|
| **API (web)** | 2 replicas | 10 | CPU > 70%, latency p95 > 500ms |
| **Prediction Worker** | 2 replicas | 8 | Queue depth > 50 |
| **Odds Ingestion Worker** | 1 replica | 4 | Schedule-based (cron) |
| **Celery Beat** | 1 replica | 1 | N/A (singleton) |
| **Redis** | 1 instance | Cluster | Memory > 80% |
| **PostgreSQL (Neon)** | Auto-scale | Auto-scale | Neon managed |

### Security Hardening

| Layer | Measures |
|-------|----------|
| **Network** | VPC isolation; security groups: only LB → API, API → DB/Redis |
| **Container** | Non-root user; read-only rootfs; drop ALL capabilities |
| **Secrets** | Platform secret stores; never in env vars; rotation every 90 days |
| **API** | Rate limiting; CORS allowlist; JWT RS256; input validation (Pydantic) |
| **Model** | Checksum verification on load; no pickle in untrusted contexts |
| **Dependencies** | `pip-audit` in CI; Dependabot PRs; pinned versions in requirements.txt |

### Monitoring & Observability

**Key Metrics (Prometheus):**
```
# Business
aiodds_predictions_total{sport,model_version,outcome}
aiodds_value_bets_detected_total{sport,edge_bucket}
aiodds_alerts_generated_total{sport,alert_type,severity}

# Technical
aiodds_prediction_latency_seconds{sport,type}  # histogram
aiodds_model_loading_duration_seconds{sport}
aiodds_odds_freshness_seconds{bookmaker,sport}
aiodds_celery_queue_depth{queue}
aiodds_db_pool_utilization
aiodds_redis_memory_bytes

# Health
aiodds_health_check_status{component}  # 1=healthy, 0=unhealthy
```

**Alert Rules (PrometheusRule):**
```yaml
- alert: HighErrorRate
  expr: rate(aiodds_api_errors_total[5m]) > 0.01
  for: 2m
  labels: {severity: critical}
  annotations: {summary: "API error rate > 1%"}

- alert: PredictionLatencyHigh
  expr: histogram_quantile(0.95, aiodds_prediction_latency_seconds) > 2
  for: 5m
  labels: {severity: warning}
  annotations: {summary: "P95 latency > 2s"}

- alert: ModelCalibrationDrift
  expr: aiodds_model_ece > 0.1
  for: 10m
  labels: {severity: warning}
  annotations: {summary: "Model ECE > 0.1, consider recalibration"}
```

**Dashboards (Grafana):**
1. **Overview:** Request rate, error rate, latency (RED metrics)
2. **Predictions:** Per-sport volume, accuracy, calibration, latency
3. **Odds:** Freshness, bookmaker coverage, movement velocity
4. **Value:** Edge distribution, Kelly stakes, EV realized vs predicted
5. **Infrastructure:** CPU, memory, disk, network, DB/Redis health
6. **Business:** Active matches, alerts fired, user engagement (future)

---

## 5. Risk Assessment & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **Model performance < 55% accuracy** | Medium | High | Baseline is logistic regression; plan XGBoost/NN ensemble in Phase 6+; calibrate aggressively |
| **Provider API rate limits / outages** | High | Medium | Mock provider fallback; multi-provider aggregation; circuit breaker pattern |
| **Live data latency > 500ms** | Medium | High | Optimize feature computation; incremental updates; WebSocket push vs polling |
| **Database migration failures** | Low | Critical | Neon branch-per-PR; backward-compatible migrations; rollback scripts tested |
| **Cross-sport feature parity drift** | Medium | Medium | Shared feature contract tests; automated parity checks in CI |
| **Regulatory / gambling compliance** | Low | Critical | Legal review before launch; geo-blocking; responsible gambling features |
| **Team knowledge silos** | Medium | Medium | Comprehensive docs; pair programming; ADR log; runbooks |

---

## 6. Timeline Estimate (Sequential Critical Path)

| Phase | Tasks | Cumulative Time | Target Date |
|-------|-------|-----------------|-------------|
| **Immediate** | Task 1 (Fixes) | 16h | Week 1 |
| **Phase 5** | Tasks 2-5 | 92h | Week 3-4 |
| **Phase 6** | Tasks 6-9 | 84h | Week 6-7 |
| **Phase 7** | Tasks 10-13 | 76h | Week 9-10 |
| **Phase 8** | Tasks 14-16 | 72h | Week 12-13 |
| **Phase 9** | Tasks 17-19 | 84h | Week 15-16 |
| **Phase 10** | Tasks 20-21 | 80h | Week 18-19 |
| **Phase 11-13** | Tasks 22-24 | 80h | Week 21-22 |

**Total Critical Path:** ~22 weeks (~5.5 months) for full production readiness

**Parallelization Opportunities:**
- Tasks 10-13 (Odds) can run parallel with Tasks 6-9 (Predictions) after Task 5
- Tasks 17-19 (API) can start after Task 6 (Prediction Engine) delivers stable interface
- Tasks 20-21 (Frontend) can develop against mock API from Task 17 design

---

## 7. Immediate Next Steps (This Week)

1. **Day 1-2:** Execute Task 1 — Fix all 54 lint/test issues per FIX_54_WORKFLOW.md
2. **Day 3:** Verify CI pipeline passes (ruff, mypy, pytest all green)
3. **Day 4-5:** Begin Task 2.1-2.3 — Dataset preparation utilities (chronological split, preprocessing)
4. **Weekend:** Design review — validate training pipeline architecture with team

---

## 8. Success Criteria (Definition of Done)

| Milestone | Criteria |
|-----------|----------|
| **Phase 5 Complete** | 3 trained baseline models; test accuracy > 55%; ECE < 0.05; calibration persisted |
| **Phase 6 Complete** | Unified prediction API; <200ms latency; confidence intervals; Redis caching working |
| **Phase 7 Complete** | 3+ bookmakers ingested; value signals generated; Kelly stakes calculated; alerts firing |
| **Phase 8 Complete** | Live WebSocket updates <500ms end-to-end; state recovery tested; deduplication working |
| **Phase 9 Complete** | All API endpoints documented (OpenAPI); auth working; rate limiting enforced |
| **Phase 10 Complete** | Dashboard loads <2s; real-time updates visible; all 3 sports navigable |
| **Phase 11-13 Complete** | 90% test coverage; staging deployment verified; monitoring dashboards live; runbooks tested |

---

## Appendix: Key File References

| Area | Key Files |
|------|-----------|
| **Core Config** | `backend/app/core/config.py`, `backend/requirements.txt` |
| **Model Loading** | `backend/app/core/model_loader.py` |
| **Sport Engines** | `backend/app/analysis/{volleyball,basketball,cricket}/baseline_engine.py` |
| **Feature Builders** | `backend/app/sports/{volleyball,basketball,cricket}/features.py` |
| **Orchestration** | `backend/orchestration/*.py` (dataset_prep, training_pipeline, model_registry, probability_calibration, model_validation) |
| **API** | `backend/app/api/v1/*.py`, `backend/app/schemas/*.py` |
| **Providers** | `backend/app/core/providers/*.py`, `backend/app/analysis/providers/*.py` |
| **Workers** | `backend/app/workers/celery.py`, `backend/app/workers/tasks.py` |
| **Frontend** | `frontend/src/{components,pages,services,store}/*.tsx` |
| **Deployment** | `docker-compose*.yml`, `backend/Dockerfile*`, `.github/workflows/ci-cd.yml` |
| **Scripts** | `scripts/extract_models.py`, `scripts/deploy/*.sh` |

---

*This development plan is a living document. Update as architecture evolves and priorities shift.*

**Generated with [Claude Code](https://claude.com/claude-code)**