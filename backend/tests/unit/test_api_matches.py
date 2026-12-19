"""Unit tests for matches API endpoints."""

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
from app.models.sport import Sport
from app.models.team import Team


@pytest_asyncio.fixture(scope="function")
async def mock_db_session() -> AsyncSession:
    """Create a mock database session."""
    session = AsyncMock(spec=AsyncSession)
    # Make commit, rollback, refresh, delete etc. work as async
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.refresh = AsyncMock()
    return session


@pytest_asyncio.fixture(scope="function")
async def client_with_db_override(mock_db_session: AsyncSession):
    """Create a test client with database dependency overridden."""
    transport = ASGITransport(app=app)

    # Override the get_db dependency
    async def get_mock_db() -> AsyncGenerator[AsyncSession, None]:
        yield mock_db_session

    app.dependency_overrides[get_db] = get_mock_db

    try:
        async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=True) as ac:
            yield ac
    finally:
        app.dependency_overrides.clear()


class TestMatchesAPI:
    """Test matches API endpoints."""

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
            actual_start=now - timedelta(minutes=50),
            current_period=2,
            home_score=45,
            away_score=42,
            home_sets_won=1,
            away_sets_won=0,
            match_data={},
            metadata_={},
            created_at=now,
            updated_at=now,
        )

    @pytest.mark.asyncio
    async def test_list_matches(self, client_with_db_override, mock_db_session: MagicMock, sample_match):
        """Test listing matches."""
        # Create mock result for count query - use MagicMock (not AsyncMock) since
        # the result methods are sync in SQLAlchemy 2.0
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        # Create mock result for list query - use MagicMock
        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_match]

        # Configure session.execute to return different results based on call order
        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/matches")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
        pagination = data["pagination"]
        assert "total" in pagination
        assert "page" in pagination
        assert "limit" in pagination

    @pytest.mark.asyncio
    async def test_list_matches_with_filters(self, client_with_db_override, mock_db_session: MagicMock, sample_match):
        """Test listing matches with filters."""
        # Create mock result for count query
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        # Create mock result for list query
        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_match]

        # Configure session.execute to return different results based on call order
        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/matches?status=live&sport=volleyball")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data

    @pytest.mark.asyncio
    async def test_get_match(self, client_with_db_override, mock_db_session: MagicMock, sample_match):
        """Test getting a single match."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_match
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get(f"/api/v1/matches/{sample_match.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_match.id)
        assert data["status"] == "live"
        assert data["home_score"] == 45
        assert data["away_score"] == 42

    @pytest.mark.asyncio
    async def test_get_match_not_found(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting a non-existent match."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get(f"/api/v1/matches/{uuid4()}")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_list_matches_with_filters(self, client_with_db_override, mock_db_session: MagicMock, sample_match):
        """Test listing matches with filters."""
        # Create mock result for count query
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        # Create mock result for list query
        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_match]

        # Configure session.execute to return different results based on call order
        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/matches?status=live&sport=volleyball")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data


class TestMatchesAPIValidation:
    """Test input validation for matches API."""

    @pytest.mark.asyncio
    async def test_list_matches_invalid_page(self, client: AsyncClient):
        """Test listing matches with invalid page parameter."""
        response = await client.get("/api/v1/matches?page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_matches_invalid_limit(self, client: AsyncClient):
        """Test listing matches with invalid limit parameter."""
        response = await client.get("/api/v1/matches?limit=101")
        assert response.status_code == 422
