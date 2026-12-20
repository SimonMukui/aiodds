"""Main FastAPI application entry point."""

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import close_db, init_db
from app.core.logging import setup_logging
from app.core.model_loader import get_model_loader
from app.core.monitoring import record_api_request, get_monitoring_stats

settings = get_settings()

# Setup logging
setup_logging()


async def register_sport_models() -> None:
    """Register sport-specific models during application startup."""
    from app.analysis.basketball.baseline_engine import register_basketball_baseline_model
    from app.analysis.cricket.baseline_engine import register_cricket_baseline_model
    from app.analysis.volleyball.engine_wrapper import register_volleyball_model
    from app.analysis.soccer.baseline_engine import register_soccer_baseline_model
    from app.analysis.baseball.baseline_engine import register_baseball_baseline_model
    from app.core.database import async_session_maker
    from app.core.model_loader import get_model_loader
    from app.core.sport_registry import get_registry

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

    # Register soccer baseline model
    register_soccer_baseline_model(session_getter, model_loader)

    # Register baseball baseline model
    register_baseball_baseline_model(session_getter, model_loader)

    registry = get_registry()
    list(registry._models.keys())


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

    # Performance monitoring middleware
    @app.middleware("http")
    async def monitoring_middleware(request: Request, call_next) -> Response:
        """Middleware to track API request performance."""
        start_time = time.time()

        # Process the request
        response = await call_next(request)

        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000

        # Determine endpoint path
        path = request.url.path
        if path.startswith("/api/v1"):
            # Extract the actual endpoint path for monitoring
            monitored_path = path
        else:
            monitored_path = path

        # Record the request metrics
        record_api_request(monitored_path, latency_ms)

        # Add performance headers
        response.headers["X-Response-Time-Ms"] = str(round(latency_ms, 2))

        return response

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