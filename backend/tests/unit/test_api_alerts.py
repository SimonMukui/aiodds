"""Unit tests for alerts API endpoints."""

import pytest
from datetime import datetime, timedelta
from httpx import AsyncClient
from uuid import uuid4
from unittest.mock import AsyncMock, patch

from app.models.alert import Alert
from app.models.opportunity import Opportunity
from app.models.match import Match
from app.models.team import Team
from app.models.sport import Sport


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
        )

    @pytest.fixture
    def sample_alert(self, sample_opportunity):
        return Alert(
            id=uuid4(),
            opportunity_id=sample_opportunity.id,
            match_id=sample_opportunity.match_id,
            classification="VALUE",
            severity="HIGH",
            title="Value Bet Detected",
            message="Strong value opportunity detected on home team",
            acknowledged=False,
            acknowledged_by=None,
            acknowledged_at=None,
            created_at=datetime.utcnow(),
        )

    @pytest.mark.asyncio
    async def test_list_alerts(self, client: AsyncClient, sample_alert):
        """Test listing alerts."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_alert]
            mock_result.scalar.return_value = 1
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/alerts")
            assert response.status_code == 200
            data = response.json()
            assert "items" in data
            assert "total" in data
            assert "page" in data
            assert "page_size" in data

    @pytest.mark.asyncio
    async def test_list_alerts_with_filters(self, client: AsyncClient, sample_alert):
        """Test listing alerts with filters."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_alert]
            mock_result.scalar.return_value = 1
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/alerts?classification=VALUE&severity=HIGH&acknowledged=false")
            assert response.status_code == 200
            data = response.json()
            assert "items" in data

    @pytest.mark.asyncio
    async def test_get_alert(self, client: AsyncClient, sample_alert):
        """Test getting a single alert."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = sample_alert
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/alerts/{sample_alert.id}")
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == str(sample_alert.id)
            assert data["classification"] == "VALUE"
            assert data["severity"] == "HIGH"
            assert data["acknowledged"] is False

    @pytest.mark.asyncio
    async def test_get_alert_not_found(self, client: AsyncClient):
        """Test getting a non-existent alert."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get(f"/api/v1/alerts/{uuid4()}")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_acknowledge_alert(self, client: AsyncClient, sample_alert):
        """Test acknowledging an alert."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = sample_alert
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session.commit = AsyncMock()
            mock_session.refresh = AsyncMock()
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.post(f"/api/v1/alerts/{sample_alert.id}/acknowledge")
            assert response.status_code == 200
            data = response.json()
            assert data["acknowledged"] is True
            assert data["acknowledged_by"] is not None
            assert "acknowledged_at" in data

    @pytest.mark.asyncio
    async def test_acknowledge_alert_not_found(self, client: AsyncClient):
        """Test acknowledging a non-existent alert."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.post(f"/api/v1/alerts/{uuid4()}/acknowledge")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_bulk_acknowledge_alerts(self, client: AsyncClient, sample_alert):
        """Test bulk acknowledging alerts."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalars.return_value.all.return_value = [sample_alert]
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session.commit = AsyncMock()
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.post(
                "/api/v1/alerts/bulk-acknowledge",
                json={"alert_ids": [str(sample_alert.id)]}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["acknowledged_count"] == 1

    @pytest.mark.asyncio
    async def test_get_unacknowledged_count(self, client: AsyncClient):
        """Test getting unacknowledged alert count."""
        with patch("app.api.v1.alerts.get_db") as mock_get_db:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.scalar.return_value = 5
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_get_db.return_value.__anext__ = AsyncMock(return_value=mock_session)

            response = await client.get("/api/v1/alerts/unacknowledged/count")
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
    async def test_list_alerts_invalid_classification(self, client: AsyncClient):
        """Test listing alerts with invalid classification parameter."""
        response = await client.get("/api/v1/alerts?classification=INVALID_CLASS")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_alerts_invalid_severity(self, client: AsyncClient):
        """Test listing alerts with invalid severity parameter."""
        response = await client.get("/api/v1/alerts?severity=INVALID_SEVERITY")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_bulk_acknowledge_invalid_ids(self, client: AsyncClient):
        """Test bulk acknowledge with invalid alert IDs."""
        response = await client.post(
            "/api/v1/alerts/bulk-acknowledge",
            json={"alert_ids": ["not-a-uuid"]}
        )
        assert response.status_code == 422