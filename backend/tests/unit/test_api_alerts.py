"""Unit tests for alerts API endpoints."""

from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.main import app
from app.models.alert import Alert, AlertLevel, AlertStatus
from app.models.match import Match
from app.models.opportunity import Opportunity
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


class TestAlertsAPI:
    """Test alerts API endpoints."""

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
            market_type="match_winner",
            selection="home",
            model_probability=0.65,
            model_implied_odds=1.85,
            bookmaker_odds=2.10,
            bookmaker_implied_prob=0.476,
            expected_value=0.15,
            edge_percentage=0.11,
            optimal_stake=0.08,
            expected_return=0.168,
            bookmaker="TestBook",
            alert_type="value",
            status="active",
            detected_at=datetime.now(UTC),
        )

    @pytest.fixture
    def sample_alert(self, sample_opportunity):
        return Alert(
            id=uuid4(),
            opportunity_id=sample_opportunity.id,
            match_id=sample_opportunity.match_id,
            alert_type="value",
            level=AlertLevel.HIGH.value,
            title="Value Bet Detected",
            message="Strong value opportunity detected on home team",
            details={},
            status=AlertStatus.NEW.value,
            acknowledged=False,
            acknowledged_by=None,
            acknowledged_at=None,
            created_at=datetime.now(UTC),
        )

    @pytest.mark.asyncio
    async def test_list_alerts(self, client_with_db_override, mock_db_session: MagicMock, sample_alert):
        """Test listing alerts."""
        # Create mock result for count query - use MagicMock (not AsyncMock) since
        # the result methods are sync in SQLAlchemy 2.0
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        # Create mock result for list query - use MagicMock
        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_alert]

        # Configure session.execute to return different results based on call order
        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/alerts")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
        pagination = data["pagination"]
        assert "total" in pagination
        assert "page" in pagination
        assert "limit" in pagination

    @pytest.mark.asyncio
    async def test_list_alerts_with_filters(self, client_with_db_override, mock_db_session: MagicMock, sample_alert):
        """Test listing alerts with filters."""
        # Create mock result for count query
        count_result = MagicMock()
        count_result.scalar.return_value = 1

        # Create mock result for list query
        list_result = MagicMock()
        list_result.scalars.return_value.all.return_value = [sample_alert]

        # Configure session.execute to return different results based on call order
        mock_db_session.execute = AsyncMock(side_effect=[count_result, list_result])

        response = await client_with_db_override.get("/api/v1/alerts?alert_type=value&level=high&acknowledged=false")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data

    @pytest.mark.asyncio
    async def test_get_alert(self, client_with_db_override, mock_db_session: MagicMock, sample_alert):
        """Test getting a single alert."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_alert
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get(f"/api/v1/alerts/{sample_alert.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_alert.id)
        assert data["alert_type"] == "value"
        assert data["level"] == "high"

    @pytest.mark.asyncio
    async def test_get_alert_not_found(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting a non-existent alert."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get(f"/api/v1/alerts/{uuid4()}")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_acknowledge_alert(self, client_with_db_override, mock_db_session: MagicMock, sample_alert):
        """Test acknowledging an alert."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_alert
        mock_db_session.execute = AsyncMock(return_value=mock_result)
        mock_db_session.commit = AsyncMock()
        mock_db_session.refresh = AsyncMock()

        response = await client_with_db_override.post(
            f"/api/v1/alerts/{sample_alert.id}/acknowledge",
            json={"user_id": "test_user"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_alert.id)

    @pytest.mark.asyncio
    async def test_acknowledge_alert_not_found(self, client_with_db_override, mock_db_session: MagicMock):
        """Test acknowledging a non-existent alert."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.post(
            f"/api/v1/alerts/{uuid4()}/acknowledge",
            json={"user_id": "test_user"}
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_bulk_acknowledge_alerts(self, client_with_db_override, mock_db_session: MagicMock, sample_alert):
        """Test bulk acknowledging alerts."""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [sample_alert]
        mock_db_session.execute = AsyncMock(return_value=mock_result)
        mock_db_session.commit = AsyncMock()

        response = await client_with_db_override.post(
            "/api/v1/alerts/bulk-acknowledge",
            json={"alert_ids": [str(sample_alert.id)]}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["acknowledged_count"] == 1

    @pytest.mark.asyncio
    async def test_get_unacknowledged_count(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting unacknowledged alert count."""
        mock_result = MagicMock()
        mock_result.scalar.return_value = 5
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/alerts/unacknowledged/count")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 5


class TestAlertsAPIValidation:
    """Test input validation for alerts API."""

    @pytest.mark.asyncio
    async def test_list_alerts_invalid_page(self, client: AsyncClient):
        """Test listing alerts with invalid page parameter."""
        response = await client.get("/api/v1/alerts?page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_alerts_invalid_alert_type(self, client: AsyncClient):
        """Test listing alerts with invalid alert_type parameter."""
        response = await client.get("/api/v1/alerts?alert_type=INVALID_TYPE")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_alerts_invalid_level(self, client: AsyncClient):
        """Test listing alerts with invalid level parameter."""
        response = await client.get("/api/v1/alerts?level=INVALID_LEVEL")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_bulk_acknowledge_invalid_ids(self, client: AsyncClient):
        """Test bulk acknowledge with invalid alert IDs."""
        response = await client.post(
            "/api/v1/alerts/bulk-acknowledge",
            json={"alert_ids": ["not-a-uuid"]}
        )
        assert response.status_code == 422
