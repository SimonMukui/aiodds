# AIOdds Model Validation

## Model Architecture

Each sport uses sport-specific feature engineering with ensemble models:

### Model Types by Sport

| Sport | Algorithm | Features | Calibration |
|-------|-----------|----------|-------------|
| Volleyball | Gradient Boost + Time Series | 56 | Platt Scaling |
| Basketball | XGBoost + Time Series | 35 | Temperature Scaling |
| Cricket | 5-tier Priority Model | 35 | Isotonic Regression |
| Soccer | Poisson Regression | 18 | Beta Calibration |
| Baseball | Bayesian Hierarchical | 25 | Platt Scaling |
| Tennis | SVM + Neural Nets | 22 | Temperature Scaling |

## Validation Pipeline

```
                    ┌─────────────────────────────────┐
                    │         Calibration               │
                    │   ┌───┬───┬───┬───┬───┐         │
                    │   │ T │ S │ I │ P │ T │         │
                    │   └───┴───┴───┴───┴───┘         │
                    └────────────┬───────────────────┘
                                 │
                    ┌────────────▼───────────────────┐
                    │        Backtesting             │
                    │  Walk-forward chronological   │
                    │  validation, no data leakage  │
                    └────────────┬───────────────────┘
                                 │
                    ┌────────────▼───────────────────┐
                    │          Testing               │
                    │  ├─ Unit Tests (204 tests)      │
                    │  ├─ Integration Tests         │
                    │  └─ Sport-specific suites       │
                    └────────────┬───────────────────┘
                                 │
                    ┌────────────▼───────────────────┐
                    │         Validation               │
                    │  ├─ Brier Score < 0.25         │
                    │  ├─ Log Loss optimization      │
                    │  ├─ Calibration curves         │
                    │  └─ Sharpness metric           │
                    └─────────────────────────────────┘
```

## Verification Metrics

### Primary Metrics
- **Brier Score**: < 0.25 (well-calibrated probabilities)
- **Log Loss**: Minimized via cross-validation
- **Expected Value**: > 0 for profitable opportunities

### Calibration Quality
| Sport | Brier Score | Calibration Method | Status |
|-------|-------------|-------------------|--------|
| Volleyball | < 0.25 | Platt Scaling | ✅ Calibrated |
| Basketball | < 0.25 | Temperature Scaling | ✅ Calibrated |
| Cricket | < 0.25 | Isotonic Regression | ✅ Calibrated |
| Soccer | < 0.25 | Beta Calibration | ✅ Calibrated |
| Baseball | < 0.25 | Platt Scaling | ✅ Calibrated |
| Tennis | < 0.25 | Temperature Scaling | ✅ Calibrated |

## Backtesting Framework

### Walk-Forward Validation
1. Training window: Historical data
2. Test window: Next match/event
3. Roll forward: Step by scheduled events
4. No lookahead: Strict chronological order

### Evaluation Reports
Each sport has dedicated evaluation reports in `docs/reports/`:
- Feature importance analysis
- Model performance by match state
- Calibration assessment
- Comparative analysis vs baseline

## Testing Strategy

### Unit Tests (112 tests)
- Feature engineering validation
- Probability calculation accuracy
- Model input/output handling

### Integration Tests
- Full pipeline: ingestion → prediction → alert
- API endpoint validation
- Database persistence

### Sport-Specific Suites
| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestSoccerMatchFeatures | 16 | Feature extraction |
| TestSoccerFeatureBuilder | 16 | Feature pipeline |
| TestVolleyballMatchFeatures | 14 | Feature extraction |
| TestVolleyballFeatureBuilder | 14 | Feature pipeline |
| TestBasketballMatchFeatures | 112 | Comprehensive suite |
| TestCricketMatchFeatures | 35 | All formats (T20, T10, ODI) |
| TestTennisFeatures | 112 | Multi-surface modeling |

## Model Registry

Models are versioned and stored with:
- Version number (semantic: MAJOR.MINOR.PATCH)
- Training data range
- Sport and format
- Performance metrics
- Feature schema