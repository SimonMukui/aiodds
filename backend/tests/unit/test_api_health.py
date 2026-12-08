"""Unit tests for health check API endpoints."""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch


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
        assert data["service"] == "ai-odds-backend"

    @pytest.mark.asyncio
    async def test_database_health_check(self, client: AsyncClient):
        """Test database health check endpoint."""
        with patch("app.api.v1.health.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_session.execute = AsyncMock()
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/health/db")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] in ["healthy", "unhealthy"]
            assert "database" in data
            assert "latency_ms" in data["database"]

    @pytest.mark.asyncio
    async def test_redis_health_check(self, client: AsyncClient):
        """Test Redis health check endpoint."""
        with patch("app.api.v1.health.get_redis") as mock_get_redis:
            mock_redis = AsyncMock()
            mock_redis.ping = AsyncMock(return_value=True)
            mock_get_redis.return_value = mock_redis

            response = await client.get("/api/v1/health/redis")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] in ["healthy", "unhealthy"]
            assert "redis" in data
            assert "latency_ms" in data["redis"]

    @pytest.mark.asyncio
    async def test_full_system_health_check(self, client: AsyncClient):
        """Test full system health check endpoint."""
        with patch("app.api.v1.health.get_db") as mock_get_db, \
             patch("app.api.v1.health.get_redis") as mock_get_redis:

            mock_session = AsyncMock()
            mock_session.execute = AsyncMock()
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            mock_redis = AsyncMock()
            mock_redis.ping = AsyncMock(return_value=True)
            mock_get_redis.return_value = mock_redis

            response = await client.get("/api/v1/health/full")
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
            assert "checks" in data
            assert "database" in data["checks"]
            assert "redis" in data["checks"]
            assert "timestamp" in data


class TestInfoEndpoints:
    """Test info endpoints."""

    @pytest.mark.asyncio
    async def test_api_info(self, client: AsyncClient):
        """Test API info endpoint."""
        response = await client.get("/api/v1/info")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "AI Live Betting Intelligence Platform"
        assert "version" in data
        assert "sports" in data
        assert "volleyball" in data["sports"]
        assert "basketball" in data["sports"]
        assert "cricket" in data["sports"]
        assert "features" in data