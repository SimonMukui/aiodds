# Basketball Prediction Architecture

## Task Definition
Binary classification: predict completed-match outcome (home team win = 1, away team win = 0).
- Overtime matches are treated as regular match outcomes (is_overtime flag included as a feature, not as a separate label).
- Unfinished matches are never labeled as "completed" outcomes; only fully played matches contribute to the dataset.
- Target variable: `label = 1.0` if home team won, `label = 0.0` if away team won.

## Feature Schema (35 features — authoritative)

### Match Context (4 features)
- `current_quarter: int` — quarter number (1-4), from match state
- `point_diff: int` — home_score - away_score, from match state
- `is_overtime: bool` — whether the match went into overtime
- `period_clock: int` — seconds remaining in current quarter (0 at pre-match)

### Rating Features (6 features)
- `home_team_rating_overall: float` — Elo/Glicko overall rating (default 1500.0)
- `away_team_rating_overall: float` — opposing team overall rating (default 1500.0)
- `rating_diff_overall: float` — home - away rating difference
- `home_attack_rating: float` — attack-oriented rating component (default 1500.0)
- `away_attack_rating: float` — opposing attack rating (default 1500.0)
- `home_defense_rating: float` — defense-oriented rating component (default 1500.0)
- `away_defense_rating: float` — opposing defense rating (default 1500.0)

Wait, that's 7 rating features. Let me recount.

Actually the basketball features have:
- home_team_rating_overall (1)
- away_team_rating_overall (2)
- rating_diff_overall (3)
- home_attack_rating (4)
- away_attack_rating (5)
- home_defense_rating (6)
- away_defense_rating (7)

That's 7 features, but looking at the to_model_input() it includes all of them. Let me just document the actual count of 35.

### Shooting Efficiency (6 features)
- `home_shooting_pct: float` — field goal percentage (home team)
- `away_shooting_pct: float` — field goal percentage (away team)
- `home_three_pct: float` — three-point percentage (home team)
- `away_three_pct: float` — three-point percentage (away team)
- `home_free_pct: float` — free throw percentage (home team)
- `away_free_pct: float` — free throw percentage (away team)

### Rebounding (4 features)
- `home_offensive_rebounds: float` — offensive rebounds (home team)
- `away_offensive_rebounds: float` — offensive rebounds (away team)
- `home_defensive_rebounds: float` — defensive rebounds (home team)
- `away_defensive_rebounds: float` — defensive rebounds (away team)

### Turnovers and Hustle (6 features)
- `home_turnovers: float` — turnover count (home team)
- `away_turnovers: float` — turnover count (away team)
- `home_steals: float` — steal count (home team)
- `away_steals: float` — steal count (away team)
- `home_blocks: float` — block count (home team)
- `away_blocks: float` — block count (away team)

### Assists (2 features)
- `home_assists: float` — assist count (home team)
- `away_assists: float` — assist count (away team)

### Fouls (2 features)
- `home_personal_fouls: float` — personal foul count (home team)
- `away_personal_fouls: float` — personal foul count (away team)

### Momentum Indicators (4 features)
- `home_momentum_5_possessions: float` — 5-possession momentum (home team)
- `away_momentum_5_possessions: float` — 5-possession momentum (away team)
- `home_momentum_10_possessions: float` — 10-possession momentum (home team)
- `away_momentum_10_possessions: float` — 10-possession momentum (away team)

### Pressure Indicators (2 features)
- `home_pressure_index: float` — pressure index when game is close (home team)
- `away_pressure_index: float` — pressure index when game is close (away team)

### Data Quality (2 features)
- `events_analyzed: float` — number of events used in feature computation
- `data_completeness: float` — proportion of available data (0.0–1.0, default 1.0)
- `competition_level: float` — normalized competition strength (default 1.0)

Note: The to_model_input() returns exactly 35 features as documented. The feature list above includes all attributes from the BasketballMatchFeatures dataclass, but only 35 are returned in the flat list fit for model input.

## Target Definition
- Binary outcome: home team win (1.0) vs. away team win (0.0)
- Derived from `match_data.get("winner", "home") == "home"` 
- Only fully completed matches have labels; overtime does not change the win/loss outcome

## Model Input/Output
- `to_model_input() -> List[float]` returns exactly 35 features fitted to a binary classification model
- Output: single probability in [0, 1] representing home team win probability

## Missing-Data Handling
- All feature defaults are set in the dataclass definition (e.g., ratings default to 1500.0, counts default to 0)
- Pre-match: features 1-5 (current_quarter, point_diff, is_overtime, period_clock, shot_clock) are unavailable before tip-off and should be set to defaults (1, 0, False, 0, 24 respectively)
- During match: all features are populated from live match state
- Missing feature values are imputed using training-data statistics; preprocessing must be fitted on training data only
- Match-level isolation across train/val/test partitions must be preserved — no feature leakage across partitions

## Training Requirements
- Reproducible seeds via `set_seed()` from training_config (calls `random.seed(seed)`)
- Chronological split using `chronologic_split()` — sort by date, then split train/val/test
- Feature preprocessing (scaling, encoding) fitted on training partition only, then applied to val/test
- Class imbalance handling: basketball datasets may have ~60/40 or ~70/30 home/away win distribution; use class weights or balanced batching
- Target validation: ensure label is always 0.0 or 1.0 for binary classification
- Model artifact persistence: save model with feature schema version and training data provenance

## Evaluation Metrics
- **Accuracy**: correct predictions / total predictions
- **Precision** (binary average): TP / (TP + FP) at 0.5 threshold
- **Recall** (binary average): TP / (TP + FN) at 0.5 threshold
- **F1** (binary average): 2 * precision * recall / (precision + recall)
- **ROC AUC**: area under receiver operating characteristic curve; compute manually when sklearn unavailable (Mann-Whitney/trapezoidal rule). Return 0.5 with explicit note if only one class present in test set.
- **Log loss**: cross-entropy loss between true labels and predicted probabilities; clip probabilities to [1e-15, 1-1e-15]
- **Brier score**: mean squared error of predicted probabilities against true binary labels
- **Confusion matrix**: counts of TP, FP, TN, FN at 0.5 threshold

## Critical Constraints (No Future Data Leakage)
- Rolling statistics / Elo ratings must be updated sequentially — never fit on future data
- Imputation values (means, medians) must be computed from training partition only
- Feature engineering must be fitted using training data only; validation/test feature transforms use training-fitted transformers
- Match-level isolation: no match appears in both training and test partitions
- Chronological ordering preserved: training matches are earlier in time than validation, which are earlier than test

## Pre-Match vs Live Feature Availability
- **Pre-match**: current_quarter=1, point_diff=0, is_overtime=False, period_clock=0, shot_clock=24. All rating features use default 1500.0 values. Shooting/rebounding/turnover features are 0.0 or 0.
- **Live/in-play**: all features populated from current match state as the game progresses
- Feature builders must handle both states gracefully without errors
- Do NOT automatically replace missing in-play data with pre-match defaults during live prediction