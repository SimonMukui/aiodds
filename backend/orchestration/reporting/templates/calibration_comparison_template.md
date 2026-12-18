# Calibration Comparison Template

## Phase 6 Stage 6.5: Model Evaluation and Calibration

**Sport:** `{sport}`
**Cricket Format:** `{format}` (T20, ODI, Test, or None for overall/non-cricket)
**Calibration Method:** `{calibration_method}` (isotonic, sigmoid, or other)

### Calibration Comparison Details
- **Sport:** `{sport}` — basketball, cricket, or volleyball
- **Format:** `{format}` — T20, ODI, or Test when format-stratified; "Overall (not format-stratified)" for non-cricket sports
- **Method:** `{calibration_method}` — Isotonic regression, sigmoid, or other calibration method

### ECE (Expected Calibration Error)
- **ECE Value:** `{ece}` — float value; N/A with reason when undefined
- **ECE Reason:** `{ece_reason}` — why ECE is undefined (empty dataset, single class, etc.)
- **PAVA Fallback:** `{pava_used}` — whether PAVA algorithm was used as fallback when sklearn unavailable

### Brier Score
- **Brier Score Value:** `{brier_score}` — lower is better (perfect = 0.0)
- **Brier Note:** `{brier_note}` — e.g., "improved after calibration" or "unavailable — no probability outputs"

### ROC AUC
- **ROC AUC Value:** `{roc_auc}` — after calibration; None if undefined
- **ROC AUC Note:** `{roc_auc_note}` — e.g., "single-class explanation: ROC AUC = 0.5 with explicit note when only one class present"

### Pre-Calibration vs Post-Calibration Comparison
| Metric | Pre-Calibration | Post-Calibration | Change |
|--------|----------------|------------------|--------|
| ECE | `{pre_ece}` | `{post_ece}` | `{ece_change}` |
| Brier Score | `{pre_brier}` | `{post_brier}` | `{brier_change}` |
| ROC AUC | `{pre_roc_auc}` | `{post_roc_auc}` | `{roc_auc_change}` |

### Verification Status
- **Status:** `{verification_status}` — Must be SOFTWARE_VERIFICATION_ONLY for mock-provider data
- **Disclaimer:** "15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy."

### Cricket Format-Stratified Calibration (when applicable)
- **T20 Calibration:** ECE `{t20_ece}`, Brier `{t20_brier}`
- **ODI Calibration:** ECE `{odi_ece}`, Brier `{odi_brier}`
- **Test Calibration:** ECE `{test_ece}`, Brier `{test_brier}`
- **Format Comparison Note:** `{format_comparison_note}` — e.g., "T20 shows best calibration quality, Test worst" or "no significant difference across formats"

### Sport Isolation
- Calibration results for basketball/cricket/volleyball kept separate
- Cricket format distinctions (T20/ODI/Test) never aggregated for cross-format comparison
- Cross-sport calibration comparison included but sport isolation maintained

### Evidence References
- Calibration run artifacts: `[artifact_uris]`
- Experiment tracking IDs: `[tracking_ids]`
- Cross-sport comparison test records: `[test_record_refs]`