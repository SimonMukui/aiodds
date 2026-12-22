# AIOdds - AI Live Betting Intelligence & Opportunity Detection Platform

## Project Rules

### Development Commands

```bash
# Start development environment
docker compose up -d

# Run backend tests
cd backend && pytest -v

# Run frontend tests
cd frontend && npm test

# Run specific sport tests
pytest backend/tests/unit/test_volleyball_features.py -v
pytest backend/tests/unit/test_basketball_features.py -v
```

### Starting from Root

```bash
# Start all services
docker compose up -d

# Run tests from root
pytest backend/tests/ -v

# Run frontend tests from root
npm test --prefix frontend
```

### Code Quality

- Run `ruff check` before commits
- Run `mypy` for type checking
- All tests must pass: 192 backend tests + 117 frontend tests (2 skipped)

### Git Workflow

- Feature branches from `main`
- PRs require review
- Commits prefixed with type: `feat:`, `fix:`, `docs:`, `refactor:`

## Key Directories

- `backend/` - FastAPI application
- `frontend/` - React + TypeScript dashboard
- `scripts/` - Migration and utility scripts
- `docs/` - Project documentation
- `docker/` - Container definitions

## Sports Covered

Volleyball, Basketball, Cricket, Soccer, Baseball, Tennis

## Status: Production Ready (Phase 7 Complete)