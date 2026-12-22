# Data Flow Map

## Input Data Sources

### Match Data Ingestion
- Raw match statistics from sports data providers
- Real-time odds feeds
- Historical match results
- Player/team performance metrics

### Data Flow Pipeline

```
Raw Match Data
    ↓
Ingestion Layer (backend/app/data/ingestion/)
    ↓
Feature Engineering (backend/app/sports/{sport}/features.py)
    ↓
Feature Builder (backend/app/sports/{sport}/feature_builder.py)
    ↓
Baseline Model Engine (backend/app/sports/{sport}/baseline_engine.py)
    ↓
Prediction Output
    ↓
API Endpoints (backend/app/api/v1/model_predictions.py)
    ↓
Dashboard/CLI Consumption
```

## Feature Engineering Flow

### Tennis Example
1. Match context: surface, tournament, round, court position
2. Recent form: win/loss record last 5 matches
3. Head-to-head: historical performance vs opponent
4. Set state: current set, games, break points
5. Momentum: winning percentage trend
6. Pressure: critical point performance
7. Interaction effects: momentum × pressure

### Output: Feature Vector
- 35-engineered features per match
- Normalized ranges
- Enum-coded categorical values
- Ready for model input

## Model Prediction Flow

### Pre-Match Prediction
```
Feature Vector → Baseline Model → Probability Output
```

### Live/Ongoing Match Prediction
```
Feature Vector (updated per point) → Baseline Model → Updated Probability
→ Calibration Layer → Final Odds-Adjusted Probability
```

## Output Destinations

### API Responses
- JSON with prediction probabilities
- Confidence metrics
- Model version information

### Alert System
- Threshold-based opportunity alerts
- Unusual pattern detection
- Model drift warnings

### Monitoring
- Prediction accuracy tracking
- Model performance trends
- Data quality metrics