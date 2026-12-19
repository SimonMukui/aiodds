"""Unit tests for health check API endpoints."""

from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_session
from app.main import app


@pytest_asyncio.fixture(scope="function")
async def mock_db_session() -> AsyncSession:
    """Create a mock database session."""
    session = AsyncMock(spec=AsyncSession)
    session.execute = AsyncMock()
    return session


@pytest_asyncio.fixture(scope="function")
async def client_with_db_override(mock_db_session: AsyncSession):
    """Create a test client with database dependency overridden."""
    transport = ASGITransport(app=app)

    async def get_mock_db() -> AsyncGenerator[AsyncSession, None]:
        yield mock_db_session

    app.dependency_overrides[get_async_session] = get_mock_db

    try:
        async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=True) as ac:
            yield ac
    finally:
        app.dependency_overrides.clear()


class TestHealthEndpoints:
    """Test health check endpoints."""

    @pytest.mark.asyncio
    async def test_basic_health_check(self, client: AsyncClient):
        """Test basic health check endpoint."""
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert data["service"] == "AI Odds Intelligence"

    @pytest.mark.asyncio
    async def test_database_health_check(self, client_with_db_override, mock_db_session: MagicMock):
        """Test database health check endpoint."""
        # Database check just calls execute(text("SELECT 1"))
        response = await client_with_db_override.get("/api/v1/health/db")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"

    @pytest.mark.asyncio
    async def test_full_system_health_check(self, client_with_db_override, mock_db_session: MagicMock):
        """Test full system health check endpoint."""
        # Redis check is not mocked, so it might fail if redis is not running.
        # But for unit tests we should mock redis too.
        # Let's mock Redis in the full health check.

        from unittest.mock import patch

        with patch("app.api.v1.health.redis.from_url") as mock_redis_factory:
            mock_redis = AsyncMock()
            mock_redis.ping = AsyncMock(return_value=True)
            mock_redis.close = AsyncMock()
            mock_redis_factory.return_value = mock_redis

            response = await client_with_db_override.get("/api/v1/health/full")
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
            assert "checks" in data
            assert data["checks"]["database"]["status"] == "healthy"
            assert data["checks"]["redis"]["status"] == "healthy"
            assert "timestamp" in data


class TestInfoEndpoints:
    """Test info endpoints."""

    @pytest.mark.asyncio
    async def test_api_info(self, client: AsyncClient):
        """Test API info endpoint."""
        response = await client.get("/api/v1/info")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "sports" in data
