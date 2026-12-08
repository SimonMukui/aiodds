# AI Live Betting Intelligence & Opportunity Detection Platform

A production-grade, multi-sport AI platform for identifying statistically supported live betting opportunities through real-time match analysis, historical performance modelling, probability estimation, bookmaker odds comparison, and intelligent alerts.

## Sports Supported
- **Volleyball** (Indoor) - Priority 1
- **Basketball** - Priority 2  
- **Cricket** (T20, T10, ODI) - Priority 3

## Core Capabilities
1. Pre-match analysis and probability estimation
2. Live match monitoring with continuous probability recalculation
3. Real-time bookmaker odds ingestion and movement tracking
4. Model probability vs market probability comparison
5. Value opportunity detection with expected value calculation
6. Automated alerts with configurable notification channels
7. Historical backtesting and model performance evaluation
8. Continuous improvement through verified historical results

## Architecture
Modular monorepo with shared analytical infrastructure and sport-specific engines.

```
/backend          # FastAPI + Python ML stack
/frontend         # React + TypeScript + Vite
/data             # Historical, fixtures, processed, models
/docker           # Docker configurations
/docs             # Documentation
/scripts          # Utility scripts
```

## Technology Stack
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, PostgreSQL
- **ML/Analytics:** pandas, NumPy, scikit-learn, XGBoost, LightGBM, SciPy, Optuna
- **Live:** asyncio, httpx, Redis, WebSockets, Celery
- **Frontend:** React, TypeScript, Vite, TailwindCSS, Recharts
- **Infrastructure:** Docker, docker-compose, GitHub Actions

## Phased Implementation

| Phase | Description | Status |
|-------|-------------|--------|
| 0 | Architecture & Feasibility Audit | 🔄 In Progress |
| 1 | Core Infrastructure | ⏳ Pending |
| 2 | Sports & Data Architecture | ⏳ Pending |
| 3 | Volleyball Intelligence Engine | ⏳ Pending |
| 4 | Basketball Intelligence Engine | ⏳ Pending |
| 5 | Cricket Intelligence Engine | ⏳ Pending |
| 6 | Odds Intelligence | ⏳ Pending |
| 7 | Opportunity & Alert Engine | ⏳ Pending |
| 8 | Real-time API & Frontend | ⏳ Pending |
| 9 | Backtesting & Validation | ⏳ Pending |
| 10 | Production Hardening | ⏳ Pending |

## Quick Start (Development)

```bash
# Start all services
docker-compose up -d

# Backend API: http://localhost:8000
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

## Documentation
- [Architecture](docs/ARCHITECTURE.md)
- [Data Sources](docs/DATA_SOURCES.md)
- [Volleyball Model](docs/VOLLEYBALL_MODEL.md)
- [Basketball Model](docs/BASKETBALL_MODEL.md)
- [Cricket Model](docs/CRICKET_MODEL.md)
- [Odds Intelligence](docs/ODDS_INTELLIGENCE.md)
- [Alert Logic](docs/ALERT_LOGIC.md)
- [Model Validation](docs/MODEL_VALIDATION.md)
- [Backtesting](docs/BACKTESTING.md)
- [API Reference](docs/API.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Runbook](docs/RUNBOOK.md)

## Important Disclaimers
- **Informational only** - Never automatically places bets or executes financial transactions
- **No guaranteed outcomes** - Every opportunity is a recommendation for human evaluation
- **No fabricated data** - All probabilities, odds, and alerts based on real data and models
- **Responsible use** - Users must comply with local regulations

## License
Proprietary - All rights reserved.