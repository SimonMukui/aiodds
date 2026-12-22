# File Catalog

## Backend Structure

### Core Application
- `backend/app/main.py` - FastAPI entry point
- `backend/app/core/database.py` - SQLAlchemy database configuration
- `backend/app/core/model_loader.py` - Model loading and management
- `backend/app/core/prediction_metrics.py` - Prediction metrics and monitoring
- `backend/app/core/anomaly_detection.py` - Anomaly detection logic
- `backend/app/core/monitoring.py` - Application monitoring
- `backend/app/core/providers/health.py` - Provider health checks
- `backend/app/core/providers/mock_provider.py` - Mock provider for testing
- `backend/app/core/sport_registry.py` - Sport registry and discovery

### API Routes
- `backend/app/api/v1/router.py` - Main API router
- `backend/app/api/v1/model_predictions.py` - Model prediction endpoints
- `backend/app/api/v1/alerts.py` - Alert management endpoints
- `backend/app/api/v1/router.py` - API router (alias/duplicate)
- `backend/app/api/data/router.py` - Data API router
- `backend/app/api/websocket.py` - WebSocket handling

### Models
- `backend/app/models/match.py` - Match model definition
- `backend/app/models/team.py` - Team model
- `backend/app/models/player.py` - Player model
- `backend/app/models/venue.py` - Venue model
- `backend/app/models/odds.py` - Odds model
- `backend/app/models/opportunity.py` - Opportunity model
- `backend/app/models/alert.py` - Alert model
- `backend/app/models/basketball.py` - Basketball-specific model
- `backend/app/models/cricket.py` - Cricket-specific model

### Sports Modules
#### Tennis
- `backend/app/sports/tennis/__init__.py` - Tennis package init
- `backend/app/sports/tennis/features.py` - Tennis feature engineering
- `backend/app/sports/tennis/feature_builder.py` - Tennis feature builder
- `backend/app/sports/tennis/models.py` - Tennis models
- `backend/app/sports/tennis/baseline_engine.py` - Tennis baseline engine
- `backend/tests/unit/test_tennis_features.py` - Tennis features tests
- `backend/tests/unit/test_tennis_baseline_engine.py` - Tennis baseline engine tests

#### Volleyball
- `backend/app/sports/volleyball/` - Volleyball module
- `backend/tests/unit/test_volleyball_features.py` - Volleyball features tests

#### Basketball
- `backend/app/sports/basketball/` - Basketball module
- `backend/tests/unit/test_basketball_features.py` - Basketball features tests
- `backend/tests/unit/test_basketball_baseline_engine.py` - Basketball baseline engine tests

#### Cricket
- `backend/app/sports/cricket/` - Cricket module
- `backend/tests/unit/test_cricket_features.py` - Cricket features tests
- `backend/tests/unit/test_cricket_baseline_engine.py` - Cricket baseline engine tests

#### Soccer
- `backend/app/sports/soccer/` - Soccer module
- `backend/tests/unit/test_soccer_features.py` - Soccer features tests
- `backend/tests/unit/test_soccer_baseline_engine.py` - Soccer baseline engine tests

#### Baseball
- `backend/app/sports/baseball/` - Baseball module
- `backend/tests/unit/test_baseball_features.py` - Baseball features tests
- `backend/tests/unit/test_baseball_baseline_engine.py` - Baseball baseline engine tests

### Orchestration
- `backend/orchestration/training_pipeline.py` - Model training pipeline
- `backend/orchestration/model_registry.py` - Model registry management
- `backend/orchestration/dataset_prep.py` - Dataset preparation
- `backend/orchestration/model_validation.py` - Model validation

### Configuration
- `backend/pyproject.toml` - Project configuration
- `backend/ruff.toml` - Linter configuration
- `backend/setup.cfg` / `backend/pyproject.toml` - Package discovery