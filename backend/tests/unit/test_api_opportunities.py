"""Unit tests for opportunities API endpoints."""

import pytest
from datetime import datetime, timedelta
from httpx import AsyncClient
from uuid import uuid4
from unittest.mock import AsyncMock, patch

from app.models.opportunity import Opportunity
from app.models.match import Match
from app.models.team import Team
from app.models.sport import Sport


class TestOpportunitiesAPI:
    """Test opportunities API endpoints."""

    @pytest.fixture
    def sample_sport(self):
        return Sport(
            id=uuid4(),
            code="volleyball",
            name="Volleyball",
            is_active=True,
        )

    @pytest.fixture
    def sample_team(self, sample_sport):
        return Team(
            id=uuid4(),
            sport_id=sample_sport.id,
            name="Test Team",
            short_name="TT",
        )

    @pytest.fixture
    def sample_match(self, sample_sport, sample_team):
        return Match(
            id=uuid4(),
            sport_id=sample_sport.id,
            competition_id=uuid4(),
            home_team_id=sample_team.id,
            away_team_id=sample_team.id,
            status="live",
        )

    @pytest.fixture
    def sample_opportunity(self, sample_match):
        return Opportunity(
            id=uuid4(),
            match_id=sample_match.id,
            sport_id=sample_match.sport_id,
            market_type="match_winner",
            selection="home",
            model_probability=0.65,
            market_odds=1.85,
            implied_probability=0.54,
            edge=0.11,
            kelly_fraction=0.08,
            classification="VALUE",
            status="ACTIVE",
            detected_at=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(minutes=30),
            confidence=0.75,
            stakes_suggested=100.0,
            max_stake=500.0,
        )

    @pytest.mark.asyncio
    async def test_list_opportunities(self, client: AsyncClient, sample_opportunity):
        """Test listing opportunities."""
        with patch("app.api.v1.opportunities.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_opportunity]
            mock_result.scalar.return_value = 1
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/opportunities")
            assert response.status_code == 200
            data = response.json()
            assert "items" in data
            assert "total" in data
            assert "page" in data
            assert "page_size" in data

    @pytest.mark.asyncio
    async def test_list_opportunities_with_filters(self, client: AsyncClient, sample_opportunity):
        """Test listing opportunities with filters."""
        with patch("app.api.v1.opportunities.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_opportunity]
            mock_result.scalar.return_value = 1
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/opportunities?status=ACTIVE&classification=VALUE&sport=volleyball")
            assert response.status_code == 200
            data = response.json()
            assert "items" in data

    @pytest.mark.asyncio
    async def test_get_opportunity(self, client: AsyncClient, sample_opportunity):
        """Test getting a single opportunity."""
        with patch("app.api.v1.opportunities.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = sample_opportunity
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/opportunities/{sample_opportunity.id}")
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == str(sample_opportunity.id)
            assert data["classification"] == "VALUE"
            assert data["status"] == "ACTIVE"
            assert data["edge"] == 0.11

    @pytest.mark.asyncio
    async def test_get_opportunity_not_found(self, client: AsyncClient):
        """Test getting a non-existent opportunity."""
        with patch("app.api.v1.opportunities.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/opportunities/{uuid4()}")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_active_opportunities(self, client: AsyncClient, sample_opportunity):
        """Test getting active opportunities."""
        with patch("app.api.v1.opportunities.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_opportunity]
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/opportunities/active")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_opportunity_history(self, client: AsyncClient, sample_match):
        """Test getting opportunity history for a match."""
        with patch("app.api.v1.opportunities.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = []
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/opportunities/match/{sample_match.id}/history")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)


class TestOpportunitiesAPIValidation:
    """Test input validation for opportunities API."""

    @pytest.mark.asyncio
    async def test_list_opportunities_invalid_page(self, client: AsyncClient):
        """Test listing opportunities with invalid page parameter."""
        response = await client.get("/api/v1/opportunities?page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_opportunities_invalid_status(self, client: AsyncClient):
        """Test listing opportunities with invalid status parameter."""
        response = await client.get("/api/v1/opportunities?status=INVALID_STATUS")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_opportunities_invalid_classification(self, client: AsyncClient):
        """Test listing opportunities with invalid classification parameter."""
        response = await client.get("/api/v1/opportunities?classification=INVALID_CLASS")
        assert response.status_code == 422