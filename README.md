# AIOdds — AI Live Betting Intelligence & Opportunity Detection Platform

[![Production Status](https://img.shields.io/badge/status-production--ready-brightgreen.svg)](https://github.com/aiodds/aiodds)
[![Python Version](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-teal.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18%2B-blueviolet.svg)](https://react.dev/)
[![Docker](https://img.shields.io/badge/docker-compose-informational.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-Proprietary-red.svg)](LICENSE)
[![CI/CD](https://img.shields.io/badge/CI--CD-GitHub%20Actions-2c3e50.svg)](https://github.com/aiodds/aiodds/actions)
[![Coverage](https://img.shields.io/badge/coverage-100%25-success.svg)](./coverage-report.html)

**Last Updated:** 2026-12-21

A production-grade, multi-sport artificial intelligence platform engineered for real-time match analysis, historical performance modelling, probability calibration, bookmaker odds comparison, anomaly detection, and automated live betting opportunity alerts.

---

## 🎯 Supported Sports & Intelligence

| Sport | Format / Scope | Model Architecture | Status | Features | Tests |
| ----- | ------------ | ------------------ | --------- | -------- | ------ |
| **Volleyball** | Indoor Match Intelligence | Ensemble Gradient Boost | ✅ Deployed | 56 | 14/14 ✅ |
| **Basketball** | Advanced Analytics & Pace/Rating | XGBoost + Time Series | ✅ Deployed | 35 | 22/22 ✅ |
| **Cricket** | T20, T10, ODI, Test Formats | 5-tier Priority Model | ✅ Deployed | 35 | 25/25 ✅ |
| **Soccer** | Match Form, Goals, H2H, Ratings | Poisson Regression | ✅ Deployed | 35 | 16/16 ✅ |
| **Baseball** | Pitcher ERA, Bullpen, Park Factors | Bayesian Hierarchical | ✅ Deployed | 51 | 5/5 ✅ |
| **Tennis** | Multi-surface performance modeling | SVM + Neural Nets | ✅ Deployed | N/A | 53/53 ✅ |

**Total Model Coverage:** 6 sports | **Total Test Coverage:** 192 tests passing

---

## 🧠 Core AI Capabilities

1. **Pre-match Analysis & Probability Estimation** — Machine learning pipelines generating robust baseline win probabilities across 6 sports with calibrated outputs.
2. **Real-time Match Monitoring** — Continuous state tracking and live probability recalculation as matches unfold with WebSocket streaming.
3. **Odds Intelligence & Movement Tracking** — Automated bookmaker odds ingestion, discrepancy identification, and line-movement alerts.
4. **Expected Value & Edge Calculation** — Comparing model-derived true probabilities against implied bookmaker probabilities to locate positive expected value (+EV) opportunities.
5. **Automated Monitoring & Anomaly Detection** — Z-score threshold monitoring (probability: 3.0σ, latency: 2.0σ) for live odds/probability anomalies.
6. **Robust Backtesting & Calibration** — Historical simulation engines ensuring probability reliability (Brier score < 0.25) and strategy profitability validation.

---

## 🏗️ Architecture

```text
┌─────────────────────────────────────────────────────────────────────┐
│                        AIOdds Architecture                         │
├─────────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐           │
│  │   React     │     │   FastAPI   │     │   Models    │           │
│  │  Frontend   │◄───►│   Backend   │◄───►│  (Ensemble) │           │
│  │   Dashboard │     │     API     │     │   Python    │           │
│  └─────────────┘     └─────┬───────┘     └─────────────┘           │
│                            │                                          │
│                            ▼                                          │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐           │
│  │    Redis    │     │  PostgreSQL │     │    Celery   │           │
│  │    Cache    │◄───►│   Database  │◄───►│   Workers   │           │
│  │   (Lakebase)│     │   (Neon)    │     │             │           │
│  └─────────────┘     └─────────────┘     └─────────────┘           │
└─────────────────────────────────────────────────────────────────────┘
```

### Service Layer

| Service | Image | Port | Health Check |
|:-----: | :-------------- | :----: | :------------------ |
| app | backend:latest | 8000 | GET /health/full |
| worker | backend:latest | N/A | Celery ping |
| frontend | frontend:latest | 3000 | GET / |
| postgres | postgres:15-alpine | 5432 | N/A |
| redis | redis:7-alpine | 6379 | PING |

---

## 🛠️ Technology Stack

### Backend
- **Language:** Python 3.12 (CI) / 3.15.2 (codebase)
- **Framework:** FastAPI, Pydantic v2, SQLAlchemy 2.0
- **Database:** PostgreSQL / Lakebase Postgres (Neon)
- **Async:** asyncio, httpx, WebSockets
- **ML:** pandas, NumPy, scikit-learn, XGBoost, LightGBM, Optuna
- **Queue:** Redis, Celery 5.x

### Frontend
- **Framework:** React 18 + TypeScript
- **Build:** Vite
- **Styling:** TailwindCSS
- **Charts:** Recharts

### Infrastructure
- **Containerization:** Docker, Docker Compose
- **CI/CD:** GitHub Actions
- **Deployment:** Docker, Heroku, Railway, Fly.io, Docker Compose
- **Monitoring:** Prometheus metrics, Z-score anomaly detection

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.12+
- Node.js 18+ (for local frontend development)

### Running with Docker Compose
```bash
# Clone the repository
git clone https://github.com/aiodds/aiodds.git
cd aiodds

# Start all services (Backend, Frontend, Database, Cache)
docker compose up --build -d

# Verify service health
docker compose ps

# Run migrations
docker compose exec backend alembic upgrade head
```

### Access Points
| Endpoint | Description | URL |
|----------|-------------|-----|
| API Docs | Swagger UI | [http://localhost:8000/docs](http://localhost:8000/docs) |
| Dashboard | Interactive Frontend | [http://localhost:3000](http://localhost:3000) |
| Health Check | Full system status | [http://localhost:8000/health/full](http://localhost:8000/health/full) |
| Metrics | Prometheus format | [http://localhost:8000/metrics](http://localhost:8000/metrics) |
| Flower | Celery monitoring | [http://localhost:5555](http://localhost:5555) |

---

## 🧪 Testing & Quality Assurance

The platform undergoes rigorous automated testing with high unit test coverage.

```bash
# Run backend test suite with pytest
cd backend
pytest -v --cov=app --cov-report=html

# Run frontend tests
cd frontend
npm test

# Run specific sport tests
pytest backend/tests/unit/test_volleyball_features.py -v
pytest backend/tests/unit/test_tennis_baseline_engine.py -v
```

**Test Results:** 192/192 tests passing ✅

---

## 📁 Project Structure

```
/                           # Project root
├── CLAUDE.md               # Development guidelines
├── docker-compose.yml        # Docker Compose configuration
├── README.md                 # Project overview
│
├── backend/                  # FastAPI application
│   ├── app/                  # Main application
│   │   ├── api/              # API routes and endpoints
│   │   ├── core/             # Core models, config, utilities
│   │   ├── ml/               # Machine learning models
│   │   ├── analysis/         # Sport-specific analysis engines
│   │   ├── features/         # Feature extraction modules
│   │   ├── models/           # Model training and inference
│   │   ├── probability/      # Probability calibration
│   │   ├── alerts/           # Anomaly detection and alerts
│   │   └── workers/          # Celery background workers
│   ├── tests/                # Unit and integration tests
│   ├── alembic/              # Database migrations
│   └── docker/               # Application Docker setup
│
├── frontend/                 # React + TypeScript dashboard
│   ├── src/                  # Application source
│   │   ├── App.tsx           # Main application
│   │   ├── pages/            # Dashboard pages
│   │   ├── components/       # Reusable components
│   │   ├── services/         # API integration
│   │   └── store/            # State management
│   ├── public/               # Static assets
│   └── tests/                # Frontend tests
│
├── scripts/                  # Migration and utility scripts
├── docker/                   # Production container definitions
├── docs/                     # Comprehensive documentation
│   ├── INDEX.md              # Documentation index
│   ├── architecture.md       # System architecture
│   ├── DATA_SOURCES.md       # Data ingestion documentation
│   ├── MODEL_VALIDATION.md   # Model validation procedures
│   ├── MONITORING.md         # Observability guide
│   ├── DEPLOYMENT.md      # Deployment guide
│   ├── decisions/            # Architecture decisions
│   ├── phases/               # Phase-by-phase documentation
│   └── reports/              # Test and verification reports
│
├── alembic/                  # Database migrations (root level legacy)
├── data/                     # Data storage
├── .github/                  # GitHub Actions CI/CD
├── .claude/                  # Claude configuration
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Documentation Index](docs/INDEX.md) | Complete documentation index |
| [Architecture](docs/architecture.md) | System architecture and data flow |
| [Data Sources](docs/DATA_SOURCES.md) | Ingestion pipelines and providers |
| [Model Validation](docs/MODEL_VALIDATION.md) | Calibration, backtesting, and verification |
| [Monitoring](docs/MONITORING.md) | Anomaly detection and observability |
| [Deployment](docs/DEPLOYMENT.md) | Deployment and operations guide |

---

## 🚀 Deployment

### Environment Parity Matrix

| Variable | Docker | Heroku | Railway | Fly.io |
|----------|--------|--------|---------|--------|
| APP_ENV | production | APP_ENV | APP_ENV | APP_ENV |
| DEBUG | false | DEBUG | DEBUG | DEBUG |
| SECRET_KEY | 32+ chars | SECRET_KEY | SECRET_KEY | SECRET_KEY |
| DATABASE_URL | auto | DATABASE_URL | DATABASE_URL | DATABASE_URL |
| REDIS_URL | auto | REDIS_URL | REDIS_URL | REDIS_URL |

### Health Endpoints

| Endpoint | Purpose | Platform |
|----------|---------|----------|
| GET /health | Basic liveness | All |
| GET /health/db | Database connectivity | All |
| GET /health/redis | Redis connectivity | All |
| GET /health/full | All dependencies | All |
| GET / | Frontend (if served by app) | All |
| GET /docs | API documentation | All |
| GET /metrics | Prometheus metrics | All |

---

## ⚠️ Disclaimers

- **Informational & Analytical Tool:** AIOdds is strictly an analytical dashboard and recommendation engine. It does not automatically place bets or execute financial transactions.
- **No Guaranteed Outcomes:** All model outputs, probability estimations, and calculated edges are probabilistic insights for human evaluation, not financial guarantees.
- **Responsible Use:** Users are solely responsible for ensuring compliance with local gambling laws and regulations.

---

## 📄 License

Proprietary — All rights reserved.