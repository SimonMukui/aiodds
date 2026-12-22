# Source of Truth

## Configuration Files

### pyproject.toml
- Package discovery configuration (`[tool.setuptools.packages.find]`)
- Project metadata and dependencies
- Setuptools version requirements

### ruff.toml (or ruff config)
- Linting rules and exceptions
- NPY002, N806, ERA001 rule configurations
- Fix references from audit completion

### CLAUDE.md
- Project-level development commands
- Docker compose configuration
- Test execution instructions
- Sports coverage listing

## Key Code Locations

### Baseline Engine Pattern
Each sport baseline engine follows the same contract:
- `train(features, targets)` - Train the model
- `predict(features)` - Make predictions
- `save(path)` - Persist model state
- `load(path)` - Load persisted model
- `register(name)` - Register in model registry

### Feature Builder Pattern
Each sport feature builder:
- Defines default feature values
- Builds feature vectors from match context
- Validates feature constraints
- Outputs model-ready input format

### Model Registry
- Central model version tracking
- Training state persistence
- Model comparison and validation

## Verification Standards

### Test Passing Criteria
- All 192 unit tests must pass
- Ruff linting must pass with no errors
- MyPy type checking must pass
- No F821 (undefined name) errors

### Report Generation
- Create verification reports after test runs
- Follow naming convention: `{sport}_{component}_{purpose}_{status}.md`
- Include key fixes applied
- Document verification date