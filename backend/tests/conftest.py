"""Test configuration and fixtures."""

import os
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from uuid import uuid4

# Set environment variables BEFORE importing the app modules
# This must happen before any app code is imported to prevent settings initialization
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/1")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("LOG_LEVEL", "DEBUG")
os.environ.setdefault("LOG_FORMAT", "json")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-unit-tests-32-char-min")
os.environ.setdefault("APP_ENV", "testing")

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.database import Base
from app.main import app
from app.models.competition import Competition
from app.models.match import Match, MatchParticipant
from app.models.sport import Sport
from app.models.team import Team
from app.models.venue import Venue
from app.models.volleyball import VolleyballTeamRating


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        os.environ["DATABASE_URL"],
        poolclass=NullPool,
        echo=False,
    )
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(test_engine) -> AsyncIterator[AsyncSession]:
    """Create a test database session with rollback."""
    async_session = async_sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session
        await session.rollback()


# Fixture for API tests that mock the database (no db dependency)
@pytest_asyncio.fixture(scope="function")
async def client() -> AsyncIterator[AsyncClient]:
    """Create a test client for API testing.

    Tests that use this fixture should mock the database dependency
    by patching app.api.v1.<module>.get_db or using dependency_overrides.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=True) as ac:
        yield ac


# Convenience fixture that provides a configured test session
@pytest_asyncio.fixture(scope="function")
def db_session_override(test_session: AsyncSession):
    """Return a callable that yields the test session for dependency overrides."""
    return test_session


# Fixtures for database-backed tests that need real data
@pytest.fixture
async def sample_sport(test_session) -> Sport:
    """Create a sample sport."""
    sport = Sport(
        id=uuid4(),
        code="volleyball",
        name="Volleyball",
        description="Indoor and beach volleyball",
        is_active=True,
    )
    test_session.add(sport)
    await test_session.commit()
    await test_session.refresh(sport)
    return sport


@pytest.fixture
async def sample_competition(test_session: AsyncSession, sample_sport: Sport) -> Competition:
    """Create a sample competition."""
    competition = Competition(
        id=uuid4(),
        sport_id=sample_sport.id,
        external_id="vb-test-2024",
        name="Test Volleyball League",
        short_name="TVL",
        country="USA",
        category="professional",
        gender="mixed",
        season="2024",
        start_date=datetime(2024, 1, 1, tzinfo=UTC),
        end_date=datetime(2024, 12, 31, tzinfo=UTC),
        is_active=True,
    )
    test_session.add(competition)
    await test_session.commit()
    await test_session.refresh(competition)
    return competition


@pytest.fixture
async def sample_venue(test_session: AsyncSession, sample_sport: Sport) -> Venue:
    """Create a sample venue."""
    venue = Venue(
        id=uuid4(),
        sport_id=sample_sport.id,
        external_id="venue-1",
        name="Test Arena",
        city="New York",
        country="USA",
        capacity=5000,
        surface="hardwood",
        indoor=True,
        altitude=10,
        timezone="America/New_York",
    )
    test_session.add(venue)
    await test_session.commit()
    await test_session.refresh(venue)
    return venue


@pytest.fixture
async def sample_team(test_session: AsyncSession, sample_sport: Sport, sample_venue: Venue) -> Team:
    """Create a sample team."""
    team = Team(
        id=uuid4(),
        sport_id=sample_sport.id,
        external_id="team-home",
        name="Home Eagles",
        short_name="HEA",
        country="USA",
        gender="mixed",
        is_national=False,
        venue_id=sample_venue.id,
    )
    test_session.add(team)
    await test_session.commit()
    await test_session.refresh(team)
    return team


@pytest.fixture
async def sample_away_team(test_session: AsyncSession, sample_sport: Sport, sample_venue: Venue) -> Team:
    """Create a sample away team."""
    team = Team(
        id=uuid4(),
        sport_id=sample_sport.id,
        external_id="team-away",
        name="Away Falcons",
        short_name="AFL",
        country="USA",
        gender="mixed",
        is_national=False,
        venue_id=sample_venue.id,
    )
    test_session.add(team)
    await test_session.commit()
    await test_session.refresh(team)
    return team


@pytest.fixture
async def sample_match(
    test_session: AsyncSession,
    sample_sport: Sport,
    sample_competition: Competition,
    sample_venue: Venue,
    sample_team: Team,
    sample_away_team: Team,
) -> Match:
    """Create a sample match."""
    match = Match(
        id=uuid4(),
        sport_id=sample_sport.id,
        competition_id=sample_competition.id,
        venue_id=sample_venue.id,
        home_team_id=sample_team.id,
        away_team_id=sample_away_team.id,
        status="live",
        match_format="best_of_5",
        scheduled_start=datetime.now(UTC) - timedelta(hours=1),
        actual_start=datetime.now(UTC) - timedelta(minutes=50),
        current_period=2,
        home_score=45,
        away_score=42,
        home_sets_won=1,
        away_sets_won=0,
        match_data={
            "sets": [
                {"home": 25, "away": 20},
                {"home": 20, "away": 22},
            ]
        },
    )
    test_session.add(match)
    await test_session.commit()
    await test_session.refresh(match)
    return match


@pytest.fixture
async def sample_match_participants(
    test_session: AsyncSession,
    sample_match: Match,
    sample_team: Team,
    sample_away_team: Team,
) -> list[MatchParticipant]:
    """Create sample match participants."""
    home_participant = MatchParticipant(
        match_id=sample_match.id,
        team_id=sample_team.id,
        is_home=True,
        lineup=[str(uuid4()) for _ in range(6)],
        substitutes=[str(uuid4()) for _ in range(6)],
    )
    away_participant = MatchParticipant(
        match_id=sample_match.id,
        team_id=sample_away_team.id,
        is_home=False,
        lineup=[str(uuid4()) for _ in range(6)],
        substitutes=[str(uuid4()) for _ in range(6)],
    )
    test_session.add_all([home_participant, away_participant])
    await test_session.commit()
    return [home_participant, away_participant]


@pytest.fixture
async def sample_volleyball_rating(
    test_session: AsyncSession,
    sample_team: Team,
    sample_competition: Competition,
) -> VolleyballTeamRating:
    """Create a sample volleyball team rating."""
    rating = VolleyballTeamRating(
        id=uuid4(),
        team_id=sample_team.id,
        competition_id=sample_competition.id,
        season="2024",
        overall_rating=65.0,
        attack_rating=70.0,
        serve_rating=60.0,
        block_rating=55.0,
        reception_rating=68.0,
        defense_rating=62.0,
        home_rating=68.0,
        away_rating=62.0,
        first_set_rating=66.0,
        deciding_set_rating=64.0,
        rotation_ratings={
            "1": 65.0, "2": 63.0, "3": 67.0, "4": 64.0, "5": 66.0, "6": 62.0
        },
        recent_form=[{"date": "2024-01-15", "result": "W", "opponent": "Team B"}],
        form_rating=68.0,
        matches_analyzed=15,
        rating_confidence=0.75,
    )
    test_session.add(rating)
    await test_session.commit()
    await test_session.refresh(rating)
    return rating
