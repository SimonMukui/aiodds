# Cricket Prediction Architecture (Format-Stratified)

## Task Definition
Multi-class classification with format-specific outcomes. Three distinct prediction tasks based on cricket format:

### T20 Format (3 outcomes)
- Label 0: batting team wins
- Label 1: bowling team wins  
- Label 2: tie
- Critical: a tie only occurs when both teams have scored the same runs after their full innings (super over excluded from standard match outcome)

### ODI Format (3 outcomes)
- Label 0: batting team wins
- Label 1: bowling team wins
- Label 2: tie
- Critical: tie is rare; in records where a tie occurs, the class should be combined with one of the win classes per addendum corrections. **See "Critical Corrections" below.**

### Test Format (3 outcomes)
- Label 0: batting team wins
- Label 1: bowling team wins
- Label 2: draw (match ends without a result after maximum overs/days)
- Critical: ongoing match state is NOT treated as a final outcome. Only matches with a definitive result (win/loss/draw) contribute to the dataset.

## Critical Corrections from Addendum
1. **T20 tie/loss class combination**: In early implementations, T20 ties were treated as a separate class alongside loss. Per addendum: ties in T20 should be combined with the loss class (label 1 = loss or tie). This ensures T20 never has 4 classes.
2. **ODI tie/loss class combination**: Similar to T20, ODI ties should be combined with the loss class when format-stratified evaluation is applied.
3. **Never aggregate ROC AUC across formats**: ROC AUC must be computed independently for T20, ODI, and Test. Aggregating AUC across formats is explicitly prohibited — each format has its own evaluation split and metric.
4. **Ongoing match state NOT treated as final outcome**: Only matches with a completed result (result field present and not "in_progress") should have labels. Matches still in progress are excluded from the labeled dataset.

## Feature Schema (35 features — authoritative)

### Match Context (4 features)
- `match_id: UUID` — unique match identifier
- `format_type: str` — "T20", "ODI", or "Test" (affects feature meaning and label space)
- `competition_level: float` — normalized competition strength (default 1.0)
- `innings_number: int` — 1 or 2, indicating which innings this feature set describes

### Rating Features (8 features)
- `batting_team_rating_overall: float` — batting team overall rating (default 1500.0)
- `bowling_team_rating_overall: float` — bowling team overall rating (default 1500.0)
- `rating_diff_overall: float` — batting - bowling rating difference
- `batting_first_innings_rating: float` — team batting first innings rating (default 1500.0)
- `batting_second_innings_rating: float` — team batting second innings rating (default 1500.0)
- `bowling_first_innings_rating: float` — bowling team first innings rating (default 1500.0)
- `bowling_second_innings_rating: float` — bowling team second innings rating (default 1500.0)
- `form_diff: float` — difference between batting and bowling form ratings (batting - bowling)

### Innings and Scoring (8 features)
- `overs_completed: float` — overs bowled in current innings (0.0+)
- `overs_remaining: float` — overs remaining in innings (computed from format)
- `overs_completed_label: str` — string label "0.0", "1.0", etc. (for serialization compatibility)
- `batting_score: int` — runs scored by batting team (0+)
- `bowling_score: int` — runs conceded by bowling team (0+)
- `batting_wickets: int` — wickets lost by batting team (0-10)
- `bowling_wickets: int` — wickets taken by bowling team (0-10)
- `target_score: int` — target runs to chase (0 if batting first/setting target)

### Run Rates (4 features)
- `current_run_rate: float` — runs per over (batting_score / overs_completed, 0 if overs_completed=0)
- `required_run_rate: float` — runs per over needed to win (computed from target and remaining resources)
- `run_rate_diff: float` — current_run_rate - required_run_rate

### Strike and Bowler Stats (4 features)
- `batsman_striker_runs: int` — runs scored by striker batter
- `batsman_striker_balls: int` — balls faced by striker
- `batsman_non_striker_runs: int` — runs by non-striker
- `batsman_non_striker_balls: int` — balls faced by non-striker

### Bowler Stats (2 features)
- `bowler_runs_conceded: int` — runs conceded by current bowler
- `bowler_balls_bowled: int` — balls bowled by current bowler

### Momentum Indicators (4 features)
- `batting_momentum_5_overs: float` — net run productivity over last 5 overs
- `bowling_momentum_5_overs: float` — complementary momentum (negative of batting momentum approx)
- `batting_momentum_10_overs: float` — net run productivity over last 10 overs
- `bowling_momentum_10_overs: float` — complementary momentum over 10 overs

### Pressure Indicators (2 features)
- `pressure_index: float` — 0.0 (low pressure) to 1.0 (high pressure, e.g., last over of final innings)
- `is_critical_over: bool` — whether the current over is critical (e.g., last over of match, powerplay)

### Data Quality (2 features)
- `events_analyzed: int` — number of cricket events used in feature computation
- `data_completeness: float` — proportion of available data (0.0–1.0, default 1.0)

## Target Definition by Format

### T20: 3 classes (win/loss/tie, with tie combined with loss)
- `label = 0.0`: batting team wins (chases target and passes it with wickets remaining)
- `label = 1.0`: loss or tie (bowling team wins OR batting team ties the score)
- `label = 2.0`: not used in current implementation (reserved for future format extensions)

*Note: Per addendum, T20 ties are combined with loss class. Effectively 2 classes: win (0) or loss/tie (1). However, the schema retains 3-class structure for format parity with ODI/Test.*

### ODI: 3 classes (win/loss/tie, with tie combined with loss)
- Same structure as T20: label 0 = batting win, label 1 = loss or tie
- Ties in ODI are extremely rare; the combined class handles this edge case

### Test: 3 classes (win/loss/draw)
- `label = 0.0`: batting team wins (follow-on avoided, team wins the match)
- `label = 1.0`: loss (bowling team wins or follow-on enforced)
- `label = 2.0`: draw (match ends without result after maximum days/overs, result is "draw" not "win")

*Note: In Test cricket, "draw" is a legitimate outcome distinct from a "tie" (both teams same runs). Never confuse draw with tie.*

## Model Input/Output
- `to_model_input() -> List[float]` returns exactly 35 features fitted to a multi-class classification model (3 classes for T20/ODI, 3 classes for Test)
- Output: probability distribution over 3 classes [P(win), P(loss), P(tie/draw)] or binary outcome depending on task configuration
- For binary tasks (e.g., "will batting team win?"), output is single probability in [0, 1]

## Missing-Data Handling
- All feature defaults set in dataclass definition (ratings 1500.0, counts 0, overs 0.0)
- `overs_remaining` is computed from format: T20 = 20 - overs_completed, ODI = 50 - overs_completed, Test = computed from days/innings
- Missing `target_score` when batting first: set to computed first-innings total
- `required_run_rate` falls back to `current_run_rate` if no target defined
- Imputation values computed from training partition only; validation/test use training-fitted transformers
- Format must be known before feature computation; format-stratified splits preserve format distribution

## Training Requirements
- Reproducible seeds via `set_seed()` from training_config
- **Format-stratified splits**: cricket uses `stratified_split_by_format()` to ensure each format (T20/ODI/Test) is represented in train/val/test splits
- Within each format stratum, chronological split is applied (`chronologic_split`)
- Feature preprocessing fitted on training data only, then applied to val/test
- Class imbalance handling: T20/ODI may have ~60/40 or ~70/30 win/loss distributions; Test may have more draw-dependent outcomes
- Target validation: ensure label is 0.0, 1.0, or 2.0 for multi-class; binary subset possible by combining classes
- Model artifact persistence: save with format, schema version, and training data provenance

## Evaluation Metrics (Format-Stratified)

### Per-Format Evaluation
- All metrics (accuracy, precision, recall, F1, ROC AUC, log loss, Brier score) computed **independently per format**
- Never aggregate ROC AUC or other metrics across T20/ODI/Test

### Multi-Class Metrics (3 classes)
- **Accuracy**: correct predictions / total predictions (across 3 classes)
- **Macro Precision**: unweighted mean of precision per class (0, 1, 2)
- **Macro Recall**: unweighted mean of recall per class
- **Macro F1**: unweighted mean of F1 per class
- **ROC AUC**: computed per class via one-vs-rest, then macro-averaged across 3 classes
  - For T20/ODI where tie class is combined with loss: ROC AUC computed on 2 effective classes
  - For Test: full 3-class ROC AUC macro-averaged

### Binary Subset Evaluation
- When evaluating batting-team-win-only: combine labels 1 and 2 (loss/tie/draw) into single negative class
- ROC AUC and log loss computable as binary metrics in this subset
- Explicitly note when metrics are from binary subset vs. full multi-class

### Cricket-Specific Notes
- **Single-class dataset**: if test set only contains one outcome class (e.g., all batting wins), ROC AUC = 0.5 with explicit note
- **Empty dataset**: accuracy = 0.0, all other metrics undefined
- **Invalid probability handling**: probabilities clipped to [1e-15, 1-1e-15] for log loss/Brier

## Critical Constraints (No Future Data Leakage)
- Format stratification must preserve format distribution across train/val/test — no format entirely in one partition
- Within each format, chronological ordering preserved (earlier matches in train, later in test)
- Rolling statistics / required_run_rate computation must be updated sequentially — never fit on future overs/wickets
- Imputation of `required_run_rate` or `runs_required` must use training-partition statistics only
- Feature engineering must be fitted using training data only; validation/test feature transforms use training-fitted transformers
- Match-level isolation: no match appears in both training and test partitions
- Format must not be inferred from future data; format is known from match metadata (competition, tournament)

## Pre-Match vs Live Feature Availability
- **Pre-match**: overs_completed=0.0, overs_remaining=format_max (20/50), batting_score=0, bowling_score=0, all wickets=0. Ratings use defaults 1500.0. current_run_rate=0.0 (division by zero handled). required_run_rate computed from pre-match assumptions or defaults.
- **Live/in-play**: all features populated from current match state as innings progress
- Feature builders must handle pre-match state gracefully (overs_completed≈0 requires division-by-zero protection in current_run_rate)
- Do NOT automatically replace live in-play data with pre-match defaults during live prediction
- Format type is always known from metadata, even pre-match