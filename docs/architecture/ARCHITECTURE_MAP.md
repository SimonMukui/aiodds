# Architecture Map

## System Overview
AIOdds is an AI Live Betting Intelligence & Opportunity Detection Platform built with FastAPI, SQLAlchemy 2.0, and Pydantic v2.

## Data Flow

```
User Request → FastAPI Router → Sport Module → Feature Engine → Baseline Model → Prediction → Odds/Opportunity
```

## Module Architecture

### Core Layer (`backend/app/core/`)
- **database.py** - SQLAlchemy 2.0 session management
- **model_loader.py** - Central model loading and caching
- **prediction_metrics.py** - Performance tracking and metrics
- **anomaly_detection.py** - Detect unusual prediction patterns
- **monitoring.py** - Application health and observability

### Sport Modules (`backend/app/sports/`)
Each sport follows the same pattern:
- **features.py** - Feature engineering from raw match data
- **feature_builder.py** - Builds feature vectors for model input
- **baseline_engine.py** - Baseline prediction model (train/predict/save/load)
- **models.py** - Domain-specific model definitions

### API Layer (`backend/app/api/`)
- **router.py** - Main endpoint routing
- **model_predictions.py** - Prediction endpoints
- **alerts.py** - Alert and opportunity detection endpoints

### Orchestration (`backend/orchestration/`)
- **training_pipeline.py** - End-to-end model training
- **model_registry.py** - Model versioning and lineage
- **dataset_prep.py** - Feature pipeline data preparation

## Key Patterns

### numpy Generator API
All random number generation uses `np.random.default_rng(seed)` pattern with:
- `rng.standard_normal()` instead of `randn()`
- `rng.integers()` instead of `randint()`
- `rng.uniform()` instead of `random()`

### Test Pattern
- Each sport has feature tests (`test_*_features.py`) and baseline engine tests (`test_*_baseline_engine.py`)
- 192 total unit tests across all sports
- pytest-asyncio with `@pytest_asyncio.fixture` decorator
- ruff NPY002 and N806 linting rules addressed

## Dependencies
- FastAPI 0.111+
- SQLAlchemy 2.0
- Pydantic v2
- numpy with Generator API compliance
- pytest, pytest-asyncio
- ruff for linting