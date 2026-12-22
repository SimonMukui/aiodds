---
name: test-reports-naming
description: Standardized naming convention for test reports and verification outputs
metadata:
  type: reference
---

# Test Report Naming Convention

## Purpose
Provide consistent, descriptive naming for test reports to make them easily identifiable and trackable.

## Format Template
`{sport}_{component}_{purpose}_{status}.{format}`

### Components
- **sport**: `tennis`, `cricket`, `baseball`, `soccer`, `basketball`
- **component**: `features`, `baselines`, `models`, `engine`, `pipeline`
- **purpose**: 
  - `verification` - Full verification run
  - `fix` - Fix verification run
  - `regression` - Regression test results
  - `ci` - CI pipeline results
- **status**: 
  - `pass` - All tests passing
  - `partial` - Partial pass with failures
  - `complete` - All tasks complete

### Examples
- `tennis_features_verification_pass.md` - Tennis features passing verification
- `tennis_testing_complete_pass.md` - All tennis tests passing
- `cricket_pipeline_verification_pass.md` - Cricket pipeline passing
- `all_sports_regression_pass.md` - Full regression test suite

## Usage
Create these files after major test runs or verification milestones. Include:
- Test summary (total/passed/failed)
- Key changes made
- Files modified
- Timestamp of verification