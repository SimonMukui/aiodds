## Phase 6 Analysis

### Current State and Pending Work
The conversation context establishes that Phase 5 is fully completed across all stages (5.1-5.4), with the system transitioning to Phase 6 execution. The explicit user directive is to "proceed automatically dont wait for a prompt" and to "Inspect, implement, test, repair, document, commit and automatically advance through all eligible Phase 6 stages."

### Stage 6.1: Architecture Documentation Corrections

#### Volleyball 56-Feature Schema Discrepancy
**Key finding**: `volleyball_feature_vector()` in `dataset_prep.py` returns 56 features, but `VolleyballMatchFeatures.to_model_input()` returns 43 features. 

**Resolution from context**: 
- The 56-feature schema is authoritative; the 43-feature `to_model_input()` is a conciseness subset
- Fix was already applied: added `serve_count: match_data.get("serve_count", 0)` to mock `VolleyballMatchState` in `dataset_prep.py`
- The 43-feature subset was never incorrect per se — it was always understood as a reduced feature set, but the full 56-feature schema must be verified and documented as authoritative

**Required documentation updates**:
- `orchestration/model_architecture_volleyball.md` must explicitly verify the 56-feature schema and document the serve_count critical fix
- The volleyball architecture must document separate match-winner and set-winner tasks
- Missing-data handling must reference the serve_count fix as the authoritative imputation approach

#### Basketball Architecture Documentation
**Required content** per Phase 6 addendum Section A:
- Binary completed-match outcome prediction task
- Overtime/invalid match handling rules (no unfinished-match-as-labeled)
- Missing-data handling: fitted using training data only, match-level isolation preserved
- Training requirements: seed reproducibility, feature schema validation, target validation
- Evaluation metrics: accuracy, precision, recall, F1, ROC AUC, log loss, Brier score
- Key architectural constraints: no future-data leakage in rolling statistics/Elo ratings/imputation/feature generation

#### Cricket Architecture Documentation (Format-Stratified)
**Required content** per Phase 6 addendum Section A:
- T20: 3 outcomes (win/loss/tie)
- ODI: 3 outcomes (win/loss/tie, with tie class combination as noted in addendum corrections)
- Test: 3 outcomes (win/loss/draw)
- Critical constraint: ongoing match state NOT treated as final outcome
- Format-specific targets and evaluation rules
- **Never aggregate ROC AUC across formats** — this is explicitly prohibited
- Format-stratified evaluation must be preserved independent of chronological split

#### Shared Infrastructure Documentation
**Required content** per Phase 6 addendum Section A:
- `verify_feature_counts()`: validates expected {basketball:35, cricket:35, volleyball:56} against actual
- `chronologic_split()`: prevents temporal leakage by sorting by date and splitting
- `stratified_split_by_format()`: cricket format-aware split, falls back to chronological for other sports
- `set_seed()` from training_config: includes `random.seed(seed)` call
- Experiment tracking common format: run identification and result comparison across sports with calibration metadata
- Model artifact persistence structure: versioning, metadata, feature schema references

### Stage 6.2: Baseline Models Implementation

#### Baseline Strategies Required
Per Phase 6 addendum Section B, each sport baseline must provide:
- Model identifier, sport and prediction task
- Feature schema version, training data provenance
- Training and test record counts
- Prediction outputs, ground-truth labels
- Accuracy and relevant classification metrics
- ROC AUC where mathematically defined
- Log loss and Brier score where probabilities exist
- Evaluation warnings (SOFTWARE_VERIFICATION_ONLY markers)
- Reproducibility metadata

#### Sport-Specific Baselines

**Basketball** (binary: completed match outcome):
- Majority-class baseline: always predict majority class from training prior
- Prior-probability baseline: predict empirical P(win) from training labels
- Regularised logistic regression: using training features only, validated on hold-out

**Cricket** (format-stratified: T20/ODI/Test):
- Format-specific majority-class baselines (separate per format)
- Format-specific prior-probability baselines
- No cross-format aggregation of metrics or ROC AUC
- Each format evaluated independently with its own test split

**Volleyball** (match-winner + set-winner tasks):
- Majority-class baseline for match-winner task
- Majority-class baseline for set-winner task  
- Prior-probability baseline using empirical win/set-win rates
- Note: 56-feature schema takes precedence in all feature vector constructions

#### Critical Constraints Across All Sports
1. **Test dataset independence**: Must not influence training, preprocessing, hyperparameter selection, or calibration
2. **Chronologic split**: All splits use chronologic_split (or stratified_split_by_format for cricket) — never random/shuffle
3. **Feature schema consistency**: Feature vectors must match declared schema length (35 for basketball/cricket, 56 for volleyball)
4. **SOFTWARE_VERIFICATION_ONLY**: All results must be marked as such due to 15-record (5 per sport) mock-provider data limitation
5. **Never present synthetic-data results as real predictive performance**

#### Expected Output Format
Each baseline evaluation should produce a `BaselineResult` object with:
- `status`: "baseline_complete" or "software_verification_only"
- `sport`: sport name
- `test_count`: number of test records
- `metrics`: dict of computed metrics
- `train_count`: training record count
- `val_count`: validation record count
- `note`: description of data limitations and verification status

### Stage 6.3-6.7: Subsequent Stages
These will follow after 6.1 and 6.2 are complete, but the autonomous execution directive means all eligible stages should advance in sequence. Key concerns across remaining stages:
- Hyperparameter optimization (6.4) must keep test set untouched until final evaluation
- Evaluation (6.5) must sport-independent comparison with baseline benchmarks
- Model registry (6.6) must support rollback to previous accepted versions
- Acceptance (6.7) will mark predictive acceptance as BLOCKED/PARTIAL given 15-record limitation, while completing engineering work

### Technical Accuracy Check
- Volleyball: 56 features authoritative, 43-feature to_model_input() is documented subset ✓
- Cricket: T20/ODI/Test never aggregate ROC AUC ✓
- All baselines: SOFTWARE_VERIFICATION_ONLY due to 15 records ✓
- No temporal leakage: chronologic splits only ✓
- Feature preprocessing: fitted on training data only ✓

### Next Immediate Action
Proceed with writing the four architecture documentation files (basketball, cricket, volleyball, shared_infrastructure), then implement Stage 6.2 baseline models for all three sports with proper SOFTWARE_VERIFICATION_ONLY markers and format-stratified cricket evaluation.