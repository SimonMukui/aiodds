"""Test configuration and fixtures."""

import asyncio
import os
from collections.abc import AsyncGenerator, Generator
from datetime import datetime, timedelta
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.database import Base, get_async_session as get_db
from app.main import app
from app.models.sport import Sport
from app.models.competition import Competition
from app.models.venue import Venue
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match, MatchParticipant
from app.models.volleyball import VolleyballTeamRating

# Override settings for testing
os.environ["DATABASE_URL"] = "postgresql+asyncpg://aiodds:aiodds@localhost:5432/aiodds_test"
os.environ["REDIS_URL"] = "redis://localhost:6379/1"
os.environ["ENVIRONMENT"] = "test"
os.environ["LOG_LEVEL"] = "DEBUG"
os.environ["LOG_FORMAT"] = "json"


@pytest_asyncio.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    from app.core.config import settings
    engine = create_async_engine(
        settings.DATABASE_URL,
        poolclass=NullPool,
        echo=False,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture(scope="function")
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session with rollback."""
    async_session = async_sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture(scope="function")
async def client(test_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create a test client with overridden database dependency."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield test_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


# Fixtures for test data
@pytest.fixture
async def sample_sport(test_session: AsyncSession) -> Sport:
    """Create a sample sport."""
    sport = Sport(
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
        sport_id=sample_sport.id,
        external_id="vb-test-2024",
        name="Test Volleyball League",
        short_name="TVL",
        country="USA",
        category="professional",
        gender="mixed",
        season="2024",
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 12, 31),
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
        sport_id=sample_sport.id,
        competition_id=sample_competition.id,
        venue_id=sample_venue.id,
        external_id="match-1",
        home_team_id=sample_team.id,
        away_team_id=sample_away_team.id,
        status="live",
        match_format="best_of_5",
        scheduled_start=datetime.utcnow() - timedelta(hours=1),
        actual_start=datetime.utcnow() - timedelta(minutes=50),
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