# Indexing Policy

## Purpose
Define the conventions and standards for creating and maintaining repository indexes, verification reports, and documentation files for the AIOdds project.

## Naming Convention

### Report Files
Format: `{sport}_{component}_{purpose}_{status}.{format}`

#### Components
- `features` - Feature engineering tests
- `baselines` - Baseline engine tests
- `models` - Model definition tests
- `engine` - Engine implementation tests
- `pipeline` - Orchestration pipeline tests

#### Purposes
- `verification` - Full verification run
- `fix` - Fix verification run
- `regression` - Regression test results
- `ci` - CI pipeline results

#### Statuses
- `pass` - All tests passing
- `partial` - Partial pass with failures
- `complete` - All tasks complete

### Example Names
- `tennis_features_verification_pass.md`
- `tennis_baseline_engine_verification_pass.md`
- `cricket_features_verification_pass.md`
- `all_sports_regression_pass.md`

## Index Files

### REPOSITORY_INDEX.md
- High-level overview of repository structure
- Sports modules summary
- Key file locations
- Test commands

### FILE_CATALOG.md
- Complete file listing by category
- Organized by module (core, API, sports, orchestration)
- Path references for all source files

### ARCHITECTURE_MAP.md
- System overview and data flow
- Module architecture diagram
- Key patterns and conventions

### DEPENDENCY_MAP.md
- Python package dependencies
- Project-level dependencies
- Sport module dependencies

### DATA_FLOW.md
- Input data sources
- Pipeline stages from raw data to predictions
- Output destinations

### SOURCE_OF_TRUTH.md
- Configuration files and their purposes
- Key code locations and contracts
- Verification standards

### INDEXING_POLICY.md
- This file - policy definitions
- Naming conventions
- File classification system

## Creation Triggers

Create/update index files after:
- Major test run completion
- Fix verification (after ruff/test fixes)
- New sport module addition
- Architecture changes
- Dependency updates
- Before repository hand-off or onboarding

## Maintenance

- Update REPOSITORY_INDEX.md when structure changes
- Refresh FILE_CATALOG.md on new file additions
- Revise ARCHITECTURE_MAP.md for significant redesigns
- Update DEPENDENCY_MAP.md for dependency changes
- Regenerate all reports after test suite modifications