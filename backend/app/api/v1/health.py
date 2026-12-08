"""Health check API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import redis.asyncio as redis

from app.core.database import get_async_session as get_session
from app.core.config import get_settings


router = APIRouter(prefix="/health", tags=["Health"])
settings = get_settings()


@router.get("", summary="Basic health check")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": "0.1.0",
        "environment": settings.app_env,
    }


@router.get("/db", summary="Database health check")
async def health_check_db(session: AsyncSession = Depends(get_session)):
    """Database connectivity health check."""
    try:
        await session.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
        }


@router.get("/redis", summary="Redis health check")
async def health_check_redis():
    """Redis connectivity health check."""
    try:
        client = redis.from_url(settings.redis_url)
        await client.ping()
        await client.close()
        return {"status": "healthy", "redis": "connected"}
    except Exception as e:
        return {
            "status": "unhealthy",
            "redis": "disconnected",
            "error": str(e),
        }


@router.get("/full", summary="Full system health check")
async def health_check_full(session: AsyncSession = Depends(get_session)):
    """Comprehensive health check for all dependencies."""
    results = {
        "status": "healthy",
        "service": settings.app_name,
        "version": "0.1.0",
        "environment": settings.app_env,
        "checks": {},
    }

    # Database
    try:
        await session.execute(text("SELECT 1"))
        results["checks"]["database"] = {"status": "healthy"}
    except Exception as e:
        results["checks"]["database"] = {"status": "unhealthy", "error": str(e)}
        results["status"] = "degraded"

    # Redis
    try:
        client = redis.from_url(settings.redis_url)
        await client.ping()
        await client.close()
        results["checks"]["redis"] = {"status": "healthy"}
    except Exception as e:
        results["checks"]["redis"] = {"status": "unhealthy", "error": str(e)}
        results["status"] = "degraded"

    return results