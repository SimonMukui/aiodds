"""Unit tests for opportunities API endpoints."""

from collections.abc import AsyncGenerator
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.main import app
from app.models.competition import Competition
from app.models.match import Match
from app.models.opportunity import Opportunity
from app.models.sport import Sport
from app.models.team import Team


@pytest_asyncio.fixture(scope="function")
async def mock_db_session() -> AsyncSession:
    """Create a mock database session."""
    session = AsyncMock(spec=AsyncSession)
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.refresh = AsyncMock()
    return session


@pytest_asyncio.fixture(scope="function")
async def client_with_db_override(mock_db_session: AsyncSession):
    """Create a test client with database dependency overridden."""
    transport = ASGITransport(app=app)

    async def get_mock_db() -> AsyncGenerator[AsyncSession, None]:
        yield mock_db_session

    app.dependency_overrides[get_db] = get_mock_db

    try:
        async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=True) as ac:
            yield ac
    finally:
        app.dependency_overrides.clear()


class TestOpportunitiesAPI:
    """Test opportunities API endpoints."""

    @pytest.fixture
    def sample_sport(self):
        now = datetime.now(UTC)
        return Sport(
            id=uuid4(),
            code="volleyball",
            name="Volleyball",
            is_active=True,
            created_at=now,
            updated_at=now,
        )

    @pytest.fixture
    def sample_competition(self, sample_sport):
        now = datetime.now(UTC)
        return Competition(
            id=uuid4(),
            sport_id=sample_sport.id,
            name="Test League",
            short_name="TL",
            season="2024",
            is_active=True,
            metadata_={},
            created_at=now,
            updated_at=now,
        )

    @pytest.fixture
    def sample_team(self, sample_sport):
        now = datetime.now(UTC)
        return Team(
            id=uuid4(),
            sport_id=sample_sport.id,
            name="Test Team",
            short_name="TT",
            metadata_={},
            created_at=now,
            updated_at=now,
        )

    @pytest.fixture
    def sample_match(self, sample_sport, sample_competition, sample_team):
        now = datetime.now(UTC)
        return Match(
            id=uuid4(),
            sport_id=sample_sport.id,
            competition_id=sample_competition.id,
            home_team_id=sample_team.id,
            away_team_id=sample_team.id,
            status="live",
            match_format="best_of_5",
            scheduled_start=now - timedelta(hours=1),
            match_data={},
            metadata_={},
            created_at=now,
            updated_at=now,
        )

    @pytest.fixture
    def sample_opportunity(self, sample_match):
        now = datetime.now(UTC)
        return Opportunity(
            id=uuid4(),
            match_id=sample_match.id,
            market_type="match_winner",
            selection="home",
            model_probability=0.65,
            model_implied_odds=1.54,
            bookmaker_odds=1.85,
            bookmaker_implied_prob=0.54,
            expected_value=0.15,
            edge_percentage=11.0,
            optimal_stake=8.0,
            expected_return=1.15,
            bookmaker="Pinnacle",
            alert_type="value",
            status="active",
            detected_at=now,
            expired_at=now + timedelta(minutes=30),
            context={},
            confidence_score=0.75,
            strength_multiplier=1.0,
            version=1,
            created_at=now,
            updated_at=now,
        )

    @pytest.mark.asyncio
    async def test_list_opportunities(self, client_with_db_override, mock_db_session: MagicMock, sample_opportunity):
        """Test listing opportunities."""
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_opportunity]

        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/opportunities")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
        assert data["pagination"]["total"] == 1

    @pytest.mark.asyncio
    async def test_list_opportunities_with_filters(self, client_with_db_override, mock_db_session: MagicMock, sample_opportunity):
        """Test listing opportunities with filters."""
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_opportunity]

        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/opportunities?status=active&alert_type=value&sport=volleyball")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data

    @pytest.mark.asyncio
    async def test_get_opportunity(self, client_with_db_override, mock_db_session: MagicMock, sample_opportunity):
        """Test getting a single opportunity."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_opportunity
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get(f"/api/v1/opportunities/{sample_opportunity.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_opportunity.id)
        assert data["alert_type"] == "value"
        assert data["status"] == "active"
        assert data["edge_percentage"] == 11.0

    @pytest.mark.asyncio
    async def test_get_opportunity_not_found(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting a non-existent opportunity."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get(f"/api/v1/opportunities/{uuid4()}")
        assert response.status_code == 404


class TestOpportunitiesAPIValidation:
    """Test input validation for opportunities API."""

    @pytest.mark.asyncio
    async def test_list_opportunities_invalid_page(self, client: AsyncClient):
        """Test listing opportunities with invalid page parameter."""
        response = await client.get("/api/v1/opportunities?page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_opportunities_invalid_limit(self, client: AsyncClient):
        """Test listing opportunities with invalid limit parameter."""
        response = await client.get("/api/v1/opportunities?limit=101")
        assert response.status_code == 422
