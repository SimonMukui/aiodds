# Repository Index

## Overview
AIOdds - AI Live Betting Intelligence & Opportunity Detection Platform

## Sports Modules
- **Tennis** - 53 unit tests, feature engineering, baseline model
- **Volleyball** - 14 unit tests, feature engineering
- **Basketball** - 22 unit tests, feature engineering, baseline model
- **Cricket** - 25 unit tests, feature engineering, baseline model
- **Soccer** - 16 unit tests, feature engineering
- **Baseball** - 5 unit tests, feature engineering, baseline model

## Key Files
- `backend/pyproject.toml` - Project configuration, setuptools package discovery
- `backend/backend/app/sports/` - Individual sport implementations
- `backend/backend/tests/unit/` - Unit tests organized by sport
- `backend/backend/app/core/` - Core FastAPI application logic
- `backend/backend/orchestration/` - Model training and validation pipelines

## Verification Reports
- `tennis_features_verification_pass.md` - Tennis features testing
- `tennis_baseline_engine_verification_pass.md` - Tennis baseline engine testing
- `baseball_features_verification_pass.md` - Baseball features testing
- `basketball_features_verification_pass.md` - Basketball features testing
- `cricket_features_verification_pass.md` - Cricket features testing
- `soccer_features_verification_pass.md` - Soccer features testing
- `volleyball_features_verification_pass.md` - Volleyball features testing

## Test Commands
```bash
cd backend && pytest -v              # Run all unit tests
pytest backend/tests/unit/test_tennis_features.py -v  # Tennis features
pytest backend/tests/unit/test_tennis_baseline_engine.py -v  # Tennis baseline
```