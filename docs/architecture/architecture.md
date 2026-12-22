# AIOdds Architecture

## System Architecture

```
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

## Service Layer

| Service | Image | Port | Health Check |
|:-----: | :-------------- | :----: | :------------------ |
| app | backend:latest | 8000 | GET /health/full |
| worker | backend:latest | N/A | Celery ping |
| frontend | frontend:latest | 3000 | GET / |
| postgres | postgres:15-alpine | 5432 | N/A |
| redis | redis:7-alpine | 6379 | PING |

## Data Flow

1. **Ingestion Layer** → Data sources feed live match data and odds
2. **Feature Engineering** → Sport-specific features extracted per match
3. **Probability Model** → Ensemble models generate calibrated probabilities
4. **Odds Comparison** → Model vs market odds, detect +EV opportunities
5. **Alert Engine** → Anomaly detection and opportunity alerts generated
6. **API Layer** → REST/WebSocket endpoints serve frontend dashboard
7. **Frontend** → Interactive visualization and opportunity monitoring

## Supported Sports

| Sport | Model Type | Features | Status |
|-------|------------|----------|--------|
| Volleyball | Gradient Boost + Time Series | 56 | Production |
| Basketball | XGBoost + Time Series | 35 | Production |
| Cricket | 5-tier Priority Model | 35 | Production |
| Soccer | Poisson Regression | Comprehensive | Production |
| Baseball | Bayesian Hierarchical | Comprehensive | Production |
| Tennis | SVM + Neural Nets | N/A | Production |

## Monitoring & Alerting

### Anomaly Detection Thresholds
- Probability change: 3.0σ (z-score)
- Latency anomaly: 2.0σ (z-score)

### Alert Classifications
- **VALUE**: Positive EV opportunity detected
- **DANGER**: Previous opportunity deteriorating
- **SHARP_MOVEMENT**: Odds movement inconsistent with model
- **WICKET_SHOCK**: Cricket post-wicket probability shift
- **SET_SHOCK**: Volleyball post-set probability shift
- **GAME_SHOCK**: Basketball major event shift