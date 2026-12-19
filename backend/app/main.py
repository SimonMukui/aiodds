"""Main FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import init_db, close_db, get_async_session_context
from app.core.logging import setup_logging
from app.api.v1.router import api_router


settings = get_settings()

# Setup logging
setup_logging()


async def register_sport_models() -> None:
    """Register sport-specific models during application startup."""
    from app.core.sport_registry import get_registry
    from app.core.database import async_session_maker
    from app.analysis.volleyball.engine_wrapper import register_volleyball_model
    from app.analysis.basketball.baseline_engine import register_basketball_baseline_model
    from app.analysis.cricket.baseline_engine import register_cricket_baseline_model

    # Create model loader instance for baseline models
    model_loader = get_model_loader()

    # Register volleyball model with full intelligence engine
    def session_getter():
        """Create and return a new async session."""
        return async_session_maker()

    register_volleyball_model(session_getter)

    # Register basketball baseline model
    register_basketball_baseline_model(session_getter, model_loader)

    # Register cricket baseline model
    register_cricket_baseline_model(session_getter, model_loader)

    registry = get_registry()
    registered = list(registry._models.keys())
    print(f"Registered models for sports: {registered}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    await init_db()

    # Register sport-specific models
    await register_sport_models()

    yield
    # Shutdown
    await close_db()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="AI Live Betting Intelligence & Opportunity Detection Platform",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )