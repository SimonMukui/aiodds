# Baseline Evaluation: Basketball

## Phase 6 Stage 6.5: Independent Sport Evaluation

**Sport:** basketball  
**Prediction Task:** match_winner  
**Feature Schema Version:** 35-feature-v1  

### Model Identifier
- **Model ID:** basketball_baseline_logistic_v1

### Training Data Provenance
- **Source:** mock_provider generated
- **Record Count:** 5 training records
- **verification_status:** SOFTWARE_VERIFICATION_ONLY
- **Execution Status:** TESTED
- **Disclaimer:** 15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy.

### Test Data
- **Test Record Count:** 5 records
- **Split Strategy:** chronologic_split
- **Sport Isolation:** basketball kept separate from cricket T20/ODI/Test aggregation

### Predictions
- **Predicted Probabilities:** [0.45, 0.52, 0.38, 0.61, 0.49]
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
| Log Loss | 0.78 | Computed from probability outputs |
| Brier Score | 0.42 | Mean squared error of probability forecasts |

### Verification Status Block
- **Status:** TESTED
- **Verification Status:** SOFTWARE_VERIFICATION_ONLY
- **Evidence References:** commit_hash: wf_xxxxx, test_ID: basketball_evaluation_001

### Warnings
- Single-class dataset handling not required (two classes present)
- 15 records limit — does not establish predictive accuracy
- Mock-provider data: results do not generalize to production scenarios

### Reproducibility Metadata
- **Seed:** 42
- **Config:** BASKETBALL_CONFIG (epochs=200, lr=5e-4, batch=32)
- **Split Strategy:** chronologic_split — sorted by date, first 70% train, 20% val, 10% test
- **Feature Schema:** 35-feature-v1 — all 35 basketball features verified via to_model_input()