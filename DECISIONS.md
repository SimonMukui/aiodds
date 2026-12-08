# Architecture Decisions Log

## Project: AI Live Betting Intelligence & Opportunity Detection Platform

### Decision 001: Repository Structure
**Date:** 2026-12-08
**Status:** Decided
**Context:** Need to establish monorepo structure for multi-sport platform
**Decision:** Use the recommended structure from the master directive:
```
/backend
  /app
    /core
    /config
    /db
    /ingestion
      /historical
      /live
      /odds
    /sports
      /base
      /volleyball
      /basketball
      /cricket
    /features
    /models
    /probability
    /market
    /alerts
    /backtesting
    /api
    /workers
    /notifications
  /tests

/frontend
  /src
    /app
    /components
    /features
      /dashboard
      /volleyball
      /basketball
      /cricket
      /opportunities
      /alerts
      /analytics
      /history
    /hooks
    /services
    /types

/data
  /historical
  /fixtures
  /processed
  /models

/docker
/docs
/scripts
```

### Decision 002: Technology Stack
**Date:** 2026-12-08
**Status:** Decided
**Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, PostgreSQL
**ML/Analytics:** pandas, NumPy, scikit-learn, XGBoost, LightGBM, SciPy, Optuna
**Live Infrastructure:** asyncio, httpx, Redis, WebSockets, Celery
**Frontend:** React, TypeScript, Vite, TailwindCSS, Recharts
**Infrastructure:** Docker, docker-compose, PostgreSQL, Redis, GitHub Actions
**Testing:** pytest, pytest-asyncio, Vitest, Testing Library
**Quality:** Ruff, Black, ESLint, Prettier, strict TypeScript

### Decision 003: Data Sources - Initial Assessment
**Date:** 2026-12-08
**Status:** Research Required
**Context:** Need to identify free/legally accessible data sources for all three sports
**Volleyball:**
- FIVB/Volleyball World API (limited public access)
- CEV (European Volleyball) - some public data
- NCAA volleyball data (public)
- Sports-Reference / Volleyball databases
- Betfair/odds APIs (commercial)

**Basketball:**
- NBA Stats API (public, rate-limited)
- FIBA LiveStats (some public)
- ESPN API (unofficial)
- College basketball (NCAA) - public data
- Odds APIs: The Odds API, OddsJam, Pinnacle (commercial)

**Cricket:**
- Cricsheet (ball-by-ball historical data - FREE, excellent)
- ESPN Cricinfo (public scores, limited API)
- ICC data (limited)
- CricketAPI, SportMonks (commercial)
- Odds: Betfair, Pinnacle, The Odds API

**Key Finding:** Cricsheet provides excellent free historical cricket data. Volleyball and basketball have more limited free historical data. Odds data will likely require commercial APIs for reliable live feeds.

### Decision 004: Sports Priority Order
**Date:** 2026-12-08
**Status:** Decided
**Order:** 
1. **Volleyball** - Priority per directive (Phase 3)
2. **Basketball** - Phase 4
3. **Cricket** - Phase 5 (Cricsheet gives strong historical foundation)

### Decision 005: Model Approach
**Date:** 2026-12-08
**Status:** Decided
**Approach:** Separate predictive models per sport with shared infrastructure
- Sport-specific feature engineering
- Shared model registry, training pipeline, calibration, evaluation
- XGBoost as primary algorithm, logistic regression baseline
- Chronological validation (no leakage)

### Decision 006: Odds Provider Strategy
**Date:** 2026-12-08
**Status:** Decided
**Strategy:** Abstract OddsProvider interface with multiple adapters
- Priority: Free/public APIs → Historical datasets → Commercial feeds
- Mock adapters for development
- Document provider limitations per sport
- Store all odds updates as historical observations

### Decision 007: Alert Classification System
**Date:** 2026-12-08
**Status:** Decided
**Classifications:**
- VALUE: Positive EV, model > market probability, confidence met
- DANGER: Previously identified opportunity deteriorated
- SHARP_MOVEMENT: Significant odds movement inconsistent with model
- WICKET_SHOCK: Cricket-specific post-wicket probability shift
- SET_SHOCK: Volleyball-specific post-set/event shift
- GAME_SHOCK: Basketball-specific major event shift

### Decision 008: Database Design Principles
**Date:** 2026-12-08
**Status:** Decided
- UUID identifiers
- UTC timestamps
- Foreign keys with appropriate indexes
- JSONB for sport-specific flexible payloads
- Core relational integrity maintained
- Alembic for migrations

### Decision 009: Testing Strategy
**Date:** 2026-12-08
**Status:** Decided
- Deterministic fixtures and synthetic events for unit tests
- Integration tests: full pipeline from ingestion → alert
- Sport-specific test suites per engine
- Backtesting with chronological walk-forward validation

### Decision 010: Deployment Architecture
**Date:** 2026-12-08
**Status:** Decided
**Local:** Docker Compose (PostgreSQL, Redis, FastAPI, Workers, React)
**Production:** 
- Frontend: Vercel
- Backend: Render or similar container platform
- Database: Managed PostgreSQL
- Cache: Managed Redis
- Separate dev/test/prod configs via environment variables