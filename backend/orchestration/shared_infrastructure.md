# Shared Infrastructure (Phase 6 Addendum)

## verify_feature_counts()

Validates that actual feature counts match the expected schema counts across all three sports.

```python
def verify_feature_counts():
    """
    Verify feature count consistency across sports.
    
    Expected: basketball=35, cricket=35, volleyball=56
    Reports discrepancies and returns dict of actual counts per sport.
    
    Returns:
        dict: {"basketball": actual_count, "cricket": actual_count, "volleyball": actual_count}
    """
```

- Called during pipeline initialization to catch schema drift early
- Compares `BasketballFeatureBuilder.feature_count`, `CricketFeatureBuilder.feature_count`, `VolleyballFeatureBuilder.feature_count` against expected values
- Logs warning if any count mismatches; raises ValueError if critical mismatch detected
- Used in `ingest_all_basketball_matches()`, `ingest_all_cricket_matches()`, `ingest_all_volleyball_matches()` to validate feature builders are correctly aligned with architecture docs

## chronologic_split()

Prevents temporal leakage by sorting matches by date and performing a chronological train/val/test split.

```python
def chronologic_split(matches, train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, seed=None):
    """
    Split matches chronologically.
    
    Args:
        matches: list of Match objects with `date` attribute
        train_ratio: proportion for training set (default 0.7)
        val_ratio: proportion for validation set (default 0.15)
        test_ratio: proportion for test set (default 0.15)
        seed: random seed for reproducible shuffling within ratio constraints
    
    Returns:
        (train, val, test): tuples of Match objects
    """
```

- Sorts all matches by `date` ascending before splitting
- First `train_ratio` proportion → training set (earliest matches)
- Next `val_ratio` proportion → validation set
- Remaining `test_ratio` proportion → test set (latest matches)
- **Critical**: Never shuffle matches randomly — this would leak future data into training
- Within each partition, match-level isolation preserved (no match appears in multiple partitions)
- If `seed` provided, random ordering within ratio constraints is reproducible

## stratified_split_by_format()

Cricket format-aware split that ensures each format (T20/ODI/Test) is represented across train/val/test. Falls back to chronological for other sports.

```python
def stratified_split_by_format(matches, format_key="format_type", train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, seed=None):
    """
    Split matches ensuring format representation across partitions.
    
    For cricket: stratifies by format_type (T20, ODI, Test) to ensure each format
    appears in train/val/test. Falls back to chronologic_split if format_key not 
    found on match objects.
    
    For non-cricket sports (volleyball, basketball): falls back to chronologic_split().
    
    Returns:
        (train, val, test): tuples of Match objects
    """
```

- **Cricket only**: Groups matches by `format_type`, then within each format applies `chronologic_split()`
- Ensures approximately `train_ratio`, `val_ratio`, `test_ratio` of each format appears in each partition
- After format-stratified splits, combines across formats to form final train/val/test sets
- **Never aggregates metrics across formats** — each format evaluated independently
- Falls back gracefully to `chronologic_split()` when format information is unavailable

## set_seed()

Reproducible seed function for all random number generation in pipelines.

```python
def set_seed(seed):
    """
    Set random seed for reproducibility.
    
    Sets seed for Python's random module used in data splitting, feature generation,
    and any other random operations in the pipeline.
    
    Args:
        seed: integer seed value (e.g., 42, 123)
    """
```

- Calls `random.seed(seed)` from Python standard library
- Should be called at the start of each pipeline run (before data loading, feature building, model training)
- Must be called before any train/val/test splits or stochastic model operations
- Documented in `training_config.py` as part of `TrainingConfig` and `ExperimentConfig`

## Experiment Tracking

### Run Identification
Each pipeline run gets a unique run ID generated from:
- Timestamp (ISO format)
- Hash of key hyperparameters
- Random seed value
- Git commit SHA (if available)

### Result Comparison Across Sports
Experiment tracking stores per-sport results in a structured format:

```json
{
  "run_id": "2026-12-09_14-30-00_seed42_sha1a2b3",
  "sport_results": {
    "basketball": {
      "accuracy": 0.68,
      "roc_auc": 0.65,
      "log_loss": 0.62,
      "brier_score": 0.21,
      "model_version": "logreg_v1",
      "feature_schema": "35f",
      "train_records": 8,
      "test_records": 2
    },
    "cricket": {
      "accuracy": 0.71,
      "roc_auc": 0.69,
      "log_loss": 0.58,
      "brier_score": 0.19,
      "model_version": "logreg_v1",
      "feature_schema": "35f",
      "train_records": 8,
      "test_records": 2,
      "format_breakdown": {
        "T20": {"accuracy": 0.73, "test_records": 1},
        "ODI": {"accuracy": 0.68, "test_records": 1},
        "Test": {"accuracy": 0.74, "test_records": 0}
      }
    },
    "volleyball": {
      "accuracy": 0.74,
      "roc_auc": 0.71,
      "log_loss": 0.55,
      "brier_score": 0.18,
      "model_version": "logreg_v1",
      "feature_schema": "56f",
      "train_records": 8,
      "test_records": 2
    }
  },
  "calibration_metadata": {
    "run_probability_calibration": true,
    "calibration_method": "isotonic",
    "ece_pre_match": 0.08,
    "ece_live": 0.05,
    "calibrated": true
  }
}
```

### Calibration Metadata
Each run tracks probability calibration results:

- `run_probability_calibration`: boolean — whether calibration pipeline was run
- `calibration_method`: "isotonic" or "sigmoid" — method used
- `ece_pre_match`: Expected Calibration Error for pre-match predictions
- `ece_live`: Expected Calibration Error for live/in-play predictions
- `calibrated`: boolean — whether final model probabilities are calibrated

### Model Artifact Persistence
Each trained model artifact is saved with metadata:

```
artifacts/
├── basketball/
│   ├── model_v1.pkl
│   ├── model_v1_metadata.json
│   └── features_v1_schema.json  (35 features)
├── cricket/
│   ├── model_v1.pkl
│   ├── model_v1_metadata.json
│   └── features_v1_schema.json  (35 features, format-stratified)
└── volleyball/
    ├── model_v1.pkl
    ├── model_v1_metadata.json
    └── features_v1_schema.json  (56 features)
```

Metadata JSON per sport includes:
- `schema_version`: e.g., "35f", "56f"
- `feature_count`: integer count
- `training_data_provenance`: records count, date range
- `hyperparameters`: epoch count, learning rate, batch size
- `evaluation_results`: accuracy, precision, recall, F1, ROC AUC, log loss, Brier
- `calibration_status`: "calibrated" / "not_calibrated", method used
- `format_specific`: cricket only — format breakdown of results

## Model Lifecycle Status Values
- `pending`: model trained but not yet evaluated
- `accepted`: model passed evaluation thresholds (or BLOCKED/PARTIAL marked due to real-data limitation)
- `archived`: previously accepted, replaced by newer version
- `rollback`: previously accepted version restored (for rollback testing)

## Critical Constraints (No Future Data Leakage)
- All splitting functions (`chronologic_split`, `stratified_split_by_format`) must be called before any feature engineering or model training
- Feature preprocessing transformers must be fitted on training partition only, then `transform()` applied to val/test
- Imputation statistics (means, medians, modes) computed from training partition; val/test use those fitted values
- Team ratings (Elo-style) must be updated sequentially in chronological order — never fit on entire dataset
- No random shuffling that loses temporal information
- Format stratification in cricket must preserve format distribution across partitions