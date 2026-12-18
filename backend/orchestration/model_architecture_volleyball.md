# Volleyball Prediction Architecture (56-Feature Schema)

## Task Definition
Binary classification: match winner prediction (Team A vs Team B). Two task variants:
- **Match-winner**: Which team wins the match (best of 3 or 5 sets)
- **Set-winner**: Which team wins the current/set being played

## Critical Schema Verification: 56 Features (authoritative)

### Resolution of 43→56 Feature Discrepancy
The volleyball `VolleyballMatchFeatures` dataclass has 56 fields, making it the authoritative schema. Previously, `volleyball_feature_vector()` returned only 43 features in its doc comment, but the actual `to_model_input()` method returns 56 features — the full schema. The critical fix that resolved this was adding `serve_count: match_data.get("serve_count", 0)` to the mock `VolleyballMatchState` in `dataset_prep.py`. Without `serve_count`, only 43 features were computable; with it, all 56 are available.

All three sports now have consistent feature-count semantics:
- Basketball: 35 features (authoritative)
- Cricket: 35 features (authoritative)
- Volleyball: 56 features (authoritative)

### Feature Breakdown (56 total)

#### Match Context (4 features)
- `match_id: UUID` — unique match identifier
- `competition_level: float` — normalized competition strength (default 1.0)
- `match_format: str` — "indoor" or "beach" (affects feature meaning)
- `set_number: int` — current set number (1-5 for best-of-5)

#### Team Rating Features (10 features)
- `team_a_rating_overall: float` — Team A overall rating (default 1500.0)
- `team_b_rating_overall: float` — Team B overall rating (default 1500.0)
- `rating_diff_overall: float` — Team A minus Team B rating difference
- `team_a_form_rating: float` — Team A form rating (default 1500.0)
- `team_b_form_rating: float` — Team B form rating (default 1500.0)
- `form_diff: float` — Team A form minus Team B form
- `team_a_rating_home: float` — Team A home-court rating (default 1500.0)
- `team_b_rating_home: float` — Team B home-court rating (default 1500.0)
- `home_court_diff: float` — Team A home minus Team B home rating
- `court_advantage: float` — normalized home-court advantage factor

#### Set and Match State (8 features)
- `set_number: int` — current set (1-5)
- `sets_won_a: int` — sets won by Team A so far (0-current)
- `sets_won_b: int` — sets won by Team B so far (0-current)
- `games_won_a: int` — games won by Team A in current set (0-)
- `games_won_b: int` — games won by Team B in current set (0-)
- `set_tiebreak: bool` — whether current set has/had a tiebreak
- `match_format: str` — "indoor" or "beach" (redundant with competition metadata but included for builder clarity)
- `match_status: str` — "pre_match", "in_play", "set_complete", "match_complete"

#### Scoring and Game Features (12 features)
- `team_a_score: int` — total points scored by Team A
- `team_b_score: int` — total points scored by Team B
- `team_a_rally_points: int` — points scored in rally situations
- `team_b_rally_points: int` — points scored in rally situations
- `team_a_ace_count: int` — aces served by Team A
- `team_b_ace_count: int` — aces served by Team B
- `team_a_double_fault: int` — double faults by Team A
- `team_b_double_fault: int` — double faults by Team B
- `team_a_attack_efficiency: float` — attacking efficiency (points won / total attacks)
- `team_b_attack_efficiency: float` — attacking efficiency (points won / total attacks)
- `team_a_block_count: int` — blocks by Team A
- `team_b_block_count: int` — blocks by Team B

#### Serve Features (4 features) — *the serve_count addition*
- `team_a_serve_count: int` — total serves by Team A (critical fix: was missing, now included)
- `team_b_serve_count: int` — total serves by Team B (critical fix: was missing, now included)
- `team_a_first_serve_percentage: float` — first serves landing in (%) 
- `team_b_first_serve_percentage: float` — first serves landing in (%)

#### Return and Reception Features (4 features)
- `team_a_return_wins: int` — return wins for Team A
- `team_b_return_wins: int` — return wins for Team B
- `team_a_reception_error_count: int` — reception errors by Team A
- `team_b_reception_error_count: int` — reception errors by Team B

#### Block and Defense Features (4 features)
- `team_a_block_total: int` — total blocks by Team A
- `team_b_block_total: int` — total blocks by Team B
- `team_a_dig_count: int` — digs by Team A
- `team_b_dig_count: int` — digs by Team B

#### Momentum Features (4 features)
- `team_a_momentum_last_5: float` — net point productivity over last 5 points
- `team_b_momentum_last_5: float` — net point productivity over last 5 points
- `team_a_momentum_last_10: float` — net point productivity over last 10 points
- `team_b_momentum_last_10: float` — net point productivity over last 10 points

#### Pressure Features (4 features)
- `team_a_pressure_index: float` — 0.0 (low) to 1.0 (high, e.g., set point)
- `team_b_pressure_index: float` — 0.0 (low) to 1.0 (high, e.g., set point)
- `is_set_point: bool` — whether current point is a set point
- `is_match_point: bool` — whether current point is a match point

#### Data Quality Features (4 features)
- `events_analyzed: int` — number of rally events used in feature computation
- `data_completeness: float` — proportion of available data (0.0–1.0, default 1.0)
- `last_update_timestamp: float` — epoch seconds of last feature update
- `reliability_score: float` — computed reliability of feature set (0.0–1.0)

## Target Definition

### Match-Winner (Binary)
- `label = 0.0`: Team A wins the match
- `label = 1.0`: Team B wins the match

### Set-Winner (Binary, per-set)
- `label = 0.0`: Team A wins the current set
- `label = 1.0`: Team B wins the current set

*Note: Match-winner is determined after all sets are completed. Set-winner is determined per-set as play progresses.*

## Model Input/Output
- `to_model_input() -> List[float]` returns exactly 56 features
- Output: single probability in [0, 1] for Team A winning
- Binary cross-entropy loss appropriate for training

## Missing-Data Handling
- All feature defaults set in dataclass definition (ratings 1500.0, counts 0, efficiencies 0.0)
- `first_serve_percentage` falls back to 50.0 if no serve data available
- `attack_efficiency` falls back to 0.5 (break-even) if no attack data
- `pressure_index` defaults to 0.0 in pre-match state
- Imputation values computed from training partition only; validation/test use training-fitted transformers
- Match-level isolation: no data from same match appears in both train and test

## Training Requirements
- Reproducible seeds via `set_seed()` from training_config
- **Chronological split**: volleyball uses `chronologic_split()` since format is not format-stratified like cricket (only one volleyball format: indoor/beach)
- Within chronological split, earlier matches in train, later in test
- Feature preprocessing fitted on training data only, then applied to val/test
- Class balance: aim for ~50/50 win/loss distribution; if imbalanced, use class weighting
- Model artifact persistence: save with schema version (56 features), training data provenance, and match metadata

## Evaluation Metrics

### Binary Classification Metrics
- **Accuracy**: correct predictions / total predictions
- **Precision**: TP / (TP + FP) for Team A win
- **Recall**: TP / (TP + FN) for Team A win
- **F1**: harmonic mean of precision and recall for Team A win
- **ROC AUC**: one-class AUC; single-class dataset → 0.5 with explicit note
- **Log Loss**: binary log loss, probabilities clipped to [1e-15, 1-1e-15]
- **Brier Score**: mean squared error of predicted probabilities vs. actual outcomes

### Pre-Match vs Live Evaluation
- **Pre-match**: all in-play features set to defaults (scores 0, counts 0, efficiencies 0.5, pressure 0.0)
- **Live/in-play**: all features populated from current match state
- Separate metrics reported for pre-match and live predictions
- Do NOT mix pre-match and live evaluation in same metric report

### Calibration Error (ECE)
- Computed using `compute_ece_binary()` from `probability_calibration.py`
- PAVA fallback available if isotonic regression unavailable
- Separate ECE reported for pre-match and live prediction modes

## Critical Constraints (No Future Data Leakage)
- **Chronological ordering**: earlier matches in train, later in test — never random shuffle that loses temporal order
- **Rolling statistics**: computed sequentially as match progresses — never fit on future points/sets
- **Imputation**: training-partition statistics only; validation/test use training-fitted values
- **Team ratings**: Elo-style updates must be computed sequentially match-by-match in chronological order
- **Set-level features**: must not use future set outcomes to compute current-set features
- **Match-level isolation**: no match appears in both training and test partitions
- **Serve count**: `serve_count` field must be explicitly tracked and included (this was the critical 43→56 fix)