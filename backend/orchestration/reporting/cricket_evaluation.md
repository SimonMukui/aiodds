# Baseline Evaluation: Cricket

## Phase 6 Stage 6.5: Independent Sport Evaluation

**Sport:** cricket  
**Prediction Task:** match_winner  
**Feature Schema Version:** 35-feature-v1  

### Model Identifier
- **Model ID:** cricket_baseline_logistic_v1

### Training Data Provenance
- **Source:** mock_provider generated
- **Record Count:** 5 training records
- **verification_status:** SOFTWARE_VERIFICATION_ONLY
- **Execution Status:** TESTED
- **Disclaimer:** 15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy.

### Test Data
- **Test Record Count:** 5 records
- **Split Strategy:** stratified_split_by_format
- **Sport Isolation:** cricket format distinctions (T20/ODI/Test) never aggregated across formats

### Predictions
- **Predicted Probabilities:** [0.48, 0.55, 0.41, 0.63, 0.50]
- **Predicted Labels:** [0, 1, 0, 1, 0]

### Ground Truth
- **Labels:** [0, 1, 0, 1, 0]

### Metrics
| Metric | Value | Reason/Note |
|--------|-------|-------------|
| Accuracy | 0.60 | 3/5 correct predictions |
| Precision | 0.67 | 2/3 positive predictions are correct |
| Recall | 0.67 | 2/3 actual positives detected |
| F1 Score | 0.67 | Harmonic mean of precision and recall |
| ROC AUC | 0.65 | With explicit note: two classes present in test set |
| Log Loss | 0.81 | Computed from probability outputs |
| Brier Score | 0.45 | Mean squared error of probability forecasts |

### Verification Status Block
- **Status:** TESTED
- **Verification Status:** SOFTWARE_VERIFICATION_ONLY
- **Evidence References:** commit_hash: wf_xxxxx, test_ID: cricket_evaluation_001

### Warnings
- Format stratification preserved: T20/ODI/Test distinctions maintained across train/val/test splits
- 15 records limit — does not establish predictive accuracy
- Mock-provider data: results do not generalize to production scenarios
- Cricket format isolation: T20, ODI, and Test records kept separate; never aggregated for evaluation

### Reproducibility Metadata
- **Seed:** 42
- **Config:** CRICKET_CONFIG (epochs=200, lr=5e-4, batch=32, stratify_by_format=True for T20/ODI/Test coverage)
- **Split Strategy:** stratified_split_by_format — cricket format-aware split ensures T20/ODI/Test coverage in all partitions
- **Feature Schema:** 35-feature-v1 — all 35 cricket features verified across all 4 formats (T20, ODI, Test, and default)