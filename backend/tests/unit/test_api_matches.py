"""Unit tests for matches API endpoints."""

import pytest
from datetime import datetime, timedelta
from httpx import AsyncClient
from uuid import uuid4
from unittest.mock import AsyncMock, patch

from app.models.match import Match
from app.models.team import Team
from app.models.sport import Sport
from app.models.competition import Competition


class TestMatchesAPI:
    """Test matches API endpoints."""

    @pytest.fixture
    def sample_sport(self):
        return Sport(
            id=uuid4(),
            code="volleyball",
            name="Volleyball",
            is_active=True,
        )

    @pytest.fixture
    def sample_competition(self, sample_sport):
        return Competition(
            id=uuid4(),
            sport_id=sample_sport.id,
            name="Test League",
            short_name="TL",
            season="2024",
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
    def sample_match(self, sample_sport, sample_competition, sample_team):
        return Match(
            id=uuid4(),
            sport_id=sample_sport.id,
            competition_id=sample_competition.id,
            home_team_id=sample_team.id,
            away_team_id=sample_team.id,
            status="live",
            match_format="best_of_5",
            scheduled_start=datetime.utcnow() - timedelta(hours=1),
            actual_start=datetime.utcnow() - timedelta(minutes=50),
            current_period=2,
            home_score=45,
            away_score=42,
            home_sets_won=1,
            away_sets_won=0,
        )

    @pytest.mark.asyncio
    async def test_list_matches(self, client: AsyncClient, sample_match):
        """Test listing matches."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_match]
            mock_result.scalar.return_value = 1
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/matches")
            assert response.status_code == 200
            data = response.json()
            assert "items" in data
            assert "total" in data
            assert "page" in data
            assert "page_size" in data

    @pytest.mark.asyncio
    async def test_list_matches_with_filters(self, client: AsyncClient, sample_match):
        """Test listing matches with filters."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_match]
            mock_result.scalar.return_value = 1
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/matches?status=live&sport=volleyball")
            assert response.status_code == 200
            data = response.json()
            assert "items" in data

    @pytest.mark.asyncio
    async def test_get_match(self, client: AsyncClient, sample_match):
        """Test getting a single match."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = sample_match
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/matches/{sample_match.id}")
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == str(sample_match.id)
            assert data["status"] == "live"
            assert data["home_score"] == 45
            assert data["away_score"] == 42

    @pytest.mark.asyncio
    async def test_get_match_not_found(self, client: AsyncClient):
        """Test getting a non-existent match."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/matches/{uuid4()}")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_live_matches(self, client: AsyncClient, sample_match):
        """Test getting live matches."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_match]
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/matches/live")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_upcoming_matches(self, client: AsyncClient):
        """Test getting upcoming matches."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = []
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/matches/upcoming")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_match_stats(self, client: AsyncClient, sample_match):
        """Test getting match statistics."""
        with patch("app.api.v1.matches.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = sample_match
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/matches/{sample_match.id}/stats")
            assert response.status_code == 200
            data = response.json()
            assert "match_id" in data
            assert "home_team" in data
            assert "away_team" in data


class TestMatchesAPIValidation:
    """Test input validation for matches API."""

    @pytest.mark.asyncio
    async def test_list_matches_invalid_page(self, client: AsyncClient):
        """Test listing matches with invalid page parameter."""
        response = await client.get("/api/v1/matches?page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_matches_invalid_page_size(self, client: AsyncClient):
        """Test listing matches with invalid page_size parameter."""
        response = await client.get("/api/v1/matches?page_size=101")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_matches_invalid_status(self, client: AsyncClient):
        """Test listing matches with invalid status parameter."""
        response = await client.get("/api/v1/matches?status=invalid_status")
        assert response.status_code == 422