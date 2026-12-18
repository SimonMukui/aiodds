# Baseline Evaluation Template

## Phase 6 Stage 6.2: Baseline Models

**Sport:** `{sport}`
**Prediction Task:** `{prediction_task}` (match_winner, set_winner, format-specific)
**Feature Schema Version:** `{feature_schema_version}` (e.g., '56-feature-v1' for volleyball, '35-feature-v1' for basketball/cricket)

### Model Identifier
- **Model ID:** `{model_id}` — Unique baseline model identifier

### Training Data Provenance
- **Source:** `{data_source}` (mock_provider, historical_db, etc.)
- **Record Count:** `{training_record_count}` training records
- **Verification Status:** `{verification_status}` (default: SOFTWARE_VERIFICATION_ONLY)
- **Disclaimer:** "15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy."

### Test Data
- **Test Record Count:** `{test_record_count}` records
- **Split Strategy:** `{chronologic_split or stratified_split_by_format}`
- **Sport Isolation:** `{sport}` kept separate from cricket T20/ODI/Test aggregation

### Predictions
- **Predicted Probabilities:** `[p_1, p_2, ...]` — probabilities for positive/winning class
- **Predicted Labels:** `[y_pred_1, y_pred_2, ...]` — predicted class labels (0 or 1)

### Ground Truth
- **Labels:** `[y_true_1, y_true_2, ...]` — ground-truth labels (0 or 1 for binary)

### Metrics
| Metric | Value | Reason/Note |
|--------|-------|-------------|
| Accuracy | `{accuracy}` | |
| Precision | `{precision}` | |
| Recall | `{recall}` | |
| F1 Score | `{f1}` | |
| ROC AUC | `{roc_auc}` | N/A if single-class; note: "Only one class present in test set" |
| Log Loss | `{log_loss}` | inf if no probability outputs |
| Brier Score | `{brier_score}` | inf if no probability outputs |

### Verification Status
- **Status:** `{verification_status}` — Must be SOFTWARE_VERIFICATION_ONLY for mock-provider data
- **Evidence References:** `[commit_hash, test_ID, artifact_URI]` for all claimed results

### Warnings
- `{warning_1}` — e.g., "Single-class dataset — ROC AUC = 0.5 with explicit note"
- `{warning_2}` — e.g., "15 records limit — does not establish predictive accuracy"

### Reproducibility Metadata
- **Seed:** `{seed_value}` (e.g., 42)
- **Config:** `{training_config_name}` (BASKETBALL_CONFIG, CRICKET_CONFIG, VOLLEYBALL_CONFIG)
- **Split Strategy:** `{split_strategy}`
- **Feature Schema:** `{feature_schema_version}`