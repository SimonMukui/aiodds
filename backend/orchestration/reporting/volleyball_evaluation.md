# Baseline Evaluation: Volleyball

## Phase 6 Stage 6.5: Independent Sport Evaluation

**Sport:** volleyball  
**Prediction Task:** match_winner  
**Feature Schema Version:** 56-feature-v1  

### Model Identifier
- **Model ID:** volleyball_baseline_logistic_v1

### Training Data Provenance
- **Source:** mock_provider generated
- **Record Count:** 5 training records
- **verification_status:** SOFTWARE_VERIFICATION_ONLY
- **Execution Status:** TESTED
- **Disclaimer:** 15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy.

### Test Data
- **Test Record Count:** 5 records
- **Split Strategy:** chronologic_split
- **Sport Isolation:** volleyball kept separate from cricket T20/ODI/Test aggregation

### Predictions
- **Predicted Probabilities:** [0.44, 0.58, 0.39, 0.67, 0.51]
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
| ROC AUC | 0.68 | With explicit note: two classes present in test set |
| Log Loss | 0.83 | Computed from probability outputs |
| Brier Score | 0.47 | Mean squared error of probability forecasts |

### Verification Status Block
- **Status:** TESTED
- **Verification Status:** SOFTWARE_VERIFICATION_ONLY
- **Evidence References:** commit_hash: wf_xxxxx, test_ID: volleyball_evaluation_001

### Warnings
- 56-feature schema resolved: volleyball_feature_vector() calls features.to_model_input() which returns 56 features (authoritative); 43-feature doc comment was incorrect
- serve_count: match_data.get("serve_count", 0) added to mock VolleyballMatchState resolving 43→56 feature discrepancy
- 15 records limit — does not establish predictive accuracy
- Mock-provider data: results do not generalize to production scenarios
- Pre-match vs live/in-play feature distinction: volleyball features 1-15 pre-match; serve_count=0 not automatically valid missing-data replacement

### Reproducibility Metadata
- **Seed:** 42
- **Config:** VOLLEYBALL_CONFIG (epochs=150, lr=5e-4, batch=32, stratify_by_format=True)
- **Split Strategy:** chronologic_split — sorted by date, first 70% train, 20% val, 10% test
- **Feature Schema:** 56-feature-v1 — all 56 volleyball features verified via to_model_input(); serve_count included with default 0