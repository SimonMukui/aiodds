# Dependency Map

## Python Dependencies

### Core Framework
- **FastAPI** - Web API framework
- **SQLAlchemy 2.0** - ORM and database abstraction
- **Pydantic v2** - Data validation and settings management

### Numerical & ML
- **numpy** - Numerical computing (Generator API compliance)
- **scipy** - Scientific computing (if applicable)
- **sklearn** - Machine learning models (if applicable)

### Testing
- **pytest** - Test framework
- **pytest-asyncio** - Async test support

### Linting & Formatting
- **ruff** - Linting (NPY002, N806, ERA001 rules addressed)
- **mypy** - Type checking

## Project Dependencies

### Backend
- Setuptools for package discovery
- `pyproject.toml` configuration

### Development Tools
- Docker & docker-compose for service orchestration
- Git for version control
- ruff for code quality

## Sport Module Dependencies

### Tennis
- Standard Python scientific stack
- No external ML dependencies (models are FastAPI-compatible)

### Volleyball
- Same as tennis

### Basketball
- Same as tennis

### Cricket
- Same as tennis

### Soccer
- Same as tennis

### Baseball
- Same as tennis