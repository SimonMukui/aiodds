"""Unit tests for model predictions API endpoints."""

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
from app.models.alert import Alert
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


@pytest.fixture
def sample_sport():
    return Sport(
        id=uuid4(),
        code="volleyball",
        name="Volleyball",
        is_active=True,
    )


@pytest.fixture
def sample_team(sample_sport):
    return Team(
        id=uuid4(),
        sport_id=sample_sport.id,
        name="Test Team",
        short_name="TT",
    )


@pytest.fixture
def sample_match(sample_sport, sample_team):
    return Match(
        id=uuid4(),
        sport_id=sample_sport.id,
        competition_id=uuid4(),
        home_team_id=sample_team.id,
        away_team_id=sample_team.id,
        status="live",
    )


@pytest.fixture
def sample_opportunity(sample_match):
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
def sample_alert(sample_opportunity):
    return Alert(
        id=uuid4(),
        opportunity_id=sample_opportunity.id,
        match_id=sample_opportunity.match_id,
        alert_type="value",
        level="high",
        title="Value Bet Detected",
        message="Strong value opportunity detected on home team",
        details={},
        status="new",
        acknowledged=False,
        acknowledged_by=None,
        acknowledged_at=None,
        created_at=datetime.now(UTC),
    )


class TestModelPredictionsAPI:
    """Test model predictions API endpoints."""

    @pytest.mark.asyncio
    async def test_get_basketball_predict(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting basketball prediction endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/basketball/predict")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "basketball"
        assert "home_win_prob" in data
        assert "away_win_prob" in data
        assert "model_implied_odds" in data
        assert "confidence" in data
        assert "match_id" in data

    @pytest.mark.asyncio
    async def test_get_basketball_info(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting basketball model info endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/basketball/info")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "basketball"
        assert "model_version" in data
        assert "feature_count" in data

    @pytest.mark.asyncio
    async def test_get_volleyball_predict(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting volleyball prediction endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/volleyball/predict")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "volleyball"
        assert "home_win_prob" in data
        assert "away_win_prob" in data
        assert "model_implied_odds" in data
        assert "confidence" in data
        assert "match_id" in data

    @pytest.mark.asyncio
    async def test_get_volleyball_info(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting volleyball model info endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/volleyball/info")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "volleyball"
        assert "model_version" in data
        assert "feature_count" in data

    @pytest.mark.asyncio
    async def test_get_cricket_predict(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting cricket prediction endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/cricket/predict")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "cricket"
        assert "home_win_prob" in data
        assert "away_win_prob" in data
        assert "model_implied_odds" in data
        assert "confidence" in data
        assert "match_id" in data

    @pytest.mark.asyncio
    async def test_get_cricket_info(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting cricket model info endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/cricket/info")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "cricket"
        assert "model_version" in data
        assert "feature_count" in data

    @pytest.mark.asyncio
    async def test_get_soccer_predict(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting soccer prediction endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/soccer/predict")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "soccer"
        assert "home_win_prob" in data
        assert "away_win_prob" in data
        assert "model_implied_odds" in data
        assert "confidence" in data
        assert "match_id" in data

    @pytest.mark.asyncio
    async def test_get_soccer_info(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting soccer model info endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/soccer/info")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "soccer"
        assert "model_version" in data
        assert "feature_count" in data

    @pytest.mark.asyncio
    async def test_get_baseball_predict(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting baseball prediction endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/baseball/predict")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "baseball"
        assert "home_win_prob" in data
        assert "away_win_prob" in data
        assert "model_implied_odds" in data
        assert "confidence" in data
        assert "match_id" in data

    @pytest.mark.asyncio
    async def test_get_baseball_info(self, client_with_db_override, mock_db_session: MagicMock):
        """Test getting baseball model info endpoint."""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        response = await client_with_db_override.get("/api/v1/models/baseball/info")
        assert response.status_code == 200
        data = response.json()
        assert data["sport"] == "baseball"
        assert "model_version" in data
        assert "feature_count" in data

    @pytest.mark.asyncio
    async def test_invalid_sport_predict(self, client_with_db_override):
        """Test prediction endpoint with invalid sport."""
        response = await client_with_db_override.get("/api/v1/models/invalid_sport/predict")
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_invalid_sport_info(self, client_with_db_override):
        """Test info endpoint with invalid sport."""
        response = await client_with_db_override.get("/api/v1/models/invalid_sport/info")
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_missing_model_predict(self, client_with_db_override, mock_db_session: MagicMock):
        """Test prediction endpoint when model is not loaded."""
        from unittest.mock import patch
        # Mock the model loader to return None for model
        with patch("app.api.v1.model_predictions.get_model_loader") as mock_loader:
            mock_instance = mock_loader.return_value
            mock_instance.load_model.return_value = None

            response = await client_with_db_override.get("/api/v1/models/basketball/predict")
            assert response.status_code == 503
