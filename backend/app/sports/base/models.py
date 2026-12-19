"""Base models and enums for all sports."""

from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Sport(StrEnum):
    """Supported sports."""
    VOLLEYBALL = "volleyball"
    BASKETBALL = "basketball"
    CRICKET = "cricket"


class MatchStatus(StrEnum):
    """Match status states."""
    SCHEDULED = "scheduled"
    LIVE = "live"
    HALFTIME = "halftime"
    BETWEEN_SETS = "between_sets"
    BETWEEN_INNINGS = "between_innings"
    FINISHED = "finished"
    POSTPONED = "postponed"
    CANCELLED = "cancelled"
    SUSPENDED = "suspended"


class MarketStatus(StrEnum):
    """Betting market status."""
    OPEN = "open"
    SUSPENDED = "suspended"
    CLOSED = "closed"
    SETTLED = "settled"


class AlertClassification(StrEnum):
    """Alert classification types."""
    VALUE = "value"
    DANGER = "danger"
    SHARP_MOVEMENT = "sharp_movement"
    WICKET_SHOCK = "wicket_shock"
    SET_SHOCK = "set_shock"
    GAME_SHOCK = "game_shock"


class OpportunityStatus(StrEnum):
    """Opportunity lifecycle status."""
    DETECTED = "detected"
    ACTIVE = "active"
    STRENGTHENING = "strengthening"
    WEAKENING = "weakening"
    EXPIRED = "expired"
    INVALIDATED = "invalidated"
    RESOLVED = "resolved"


class BetOutcome(StrEnum):
    """Bet outcome for backtesting."""
    WIN = "win"
    LOSS = "loss"
    PUSH = "push"
    VOID = "void"
    PENDING = "pending"


# ===========================================
# Database Models
# ===========================================

class SportModel(Base):
    """Sport reference table."""
    __tablename__ = "sports"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))


class CompetitionModel(Base):
    """Competition/league/tournament."""
    __tablename__ = "competitions"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    sport_id = Column(PGUUID(as_uuid=True), ForeignKey("sports.id"), nullable=False, index=True)
    external_id = Column(String(100), index=True)
    name = Column(String(200), nullable=False)
    short_name = Column(String(50))
    country = Column(String(100))
    category = Column(String(50))  # e.g., "international", "domestic", "college"
    gender = Column(String(20))  # "men", "women", "mixed"
    season = Column(String(20))
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    sport = relationship("SportModel")
    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_competition_sport_external"),
        Index("ix_competition_sport_season", "sport_id", "season"),
    )


class TeamModel(Base):
    """Team/player entity."""
    __tablename__ = "teams"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    sport_id = Column(PGUUID(as_uuid=True), ForeignKey("sports.id"), nullable=False, index=True)
    external_id = Column(String(100), index=True)
    name = Column(String(200), nullable=False)
    short_name = Column(String(50))
    country = Column(String(100))
    gender = Column(String(20))
    is_national = Column(Boolean, default=False)
    venue_id = Column(PGUUID(as_uuid=True), ForeignKey("venues.id"), nullable=True)
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    sport = relationship("SportModel")
    venue = relationship("VenueModel")
    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_team_sport_external"),
    )


class VenueModel(Base):
    """Venue/stadium."""
    __tablename__ = "venues"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    sport_id = Column(PGUUID(as_uuid=True), ForeignKey("sports.id"), nullable=False)
    external_id = Column(String(100), index=True)
    name = Column(String(200), nullable=False)
    city = Column(String(100))
    country = Column(String(100))
    capacity = Column(Integer)
    surface = Column(String(50))  # e.g., "hardwood", "grass", "clay", "indoor"
    indoor = Column(Boolean, default=True)
    altitude = Column(Integer)  # meters
    timezone = Column(String(50))
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    sport = relationship("SportModel")


class MatchModel(Base):
    """Match/fixture."""
    __tablename__ = "matches"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    sport_id = Column(PGUUID(as_uuid=True), ForeignKey("sports.id"), nullable=False, index=True)
    competition_id = Column(PGUUID(as_uuid=True), ForeignKey("competitions.id"), nullable=False, index=True)
    venue_id = Column(PGUUID(as_uuid=True), ForeignKey("venues.id"), nullable=True)
    external_id = Column(String(100), index=True)
    home_team_id = Column(PGUUID(as_uuid=True), ForeignKey("teams.id"), nullable=False, index=True)
    away_team_id = Column(PGUUID(as_uuid=True), ForeignKey("teams.id"), nullable=False, index=True)
    status = Column(SQLEnum(MatchStatus), default=MatchStatus.SCHEDULED, nullable=False, index=True)
    match_format = Column(String(50))  # e.g., "best_of_5", "4x10min", "T20"
    scheduled_start = Column(DateTime, nullable=False, index=True)
    actual_start = Column(DateTime)
    actual_end = Column(DateTime)
    current_period = Column(Integer)  # set, quarter, innings
    home_score = Column(Integer, default=0)
    away_score = Column(Integer, default=0)
    home_sets_won = Column(Integer, default=0)
    away_sets_won = Column(Integer, default=0)
    winner_id = Column(PGUUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    match_data = Column(JSONB, default=dict)  # Sport-specific state
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    sport = relationship("SportModel")
    competition = relationship("CompetitionModel")
    venue = relationship("VenueModel")
    home_team = relationship("TeamModel", foreign_keys=[home_team_id])
    away_team = relationship("TeamModel", foreign_keys=[away_team_id])
    winner = relationship("TeamModel", foreign_keys=[winner_id])

    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_match_sport_external"),
        Index("ix_match_scheduled_start", "scheduled_start"),
        Index("ix_match_status_sport", "status", "sport_id"),
    )


class MatchParticipantModel(Base):
    """Match participant with lineups."""
    __tablename__ = "match_participants"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    match_id = Column(PGUUID(as_uuid=True), ForeignKey("matches.id"), nullable=False, index=True)
    team_id = Column(PGUUID(as_uuid=True), ForeignKey("teams.id"), nullable=False, index=True)
    is_home = Column(Boolean, default=False)
    lineup = Column(JSONB, default=list)  # Player IDs and positions
    substitutes = Column(JSONB, default=list)
    coach_id = Column(PGUUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    match = relationship("MatchModel")
    team = relationship("TeamModel")
    coach = relationship("PlayerModel")

    __table_args__ = (
        UniqueConstraint("match_id", "team_id", name="uq_match_participant"),
    )


class PlayerModel(Base):
    """Player entity."""
    __tablename__ = "players"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    sport_id = Column(PGUUID(as_uuid=True), ForeignKey("sports.id"), nullable=False, index=True)
    team_id = Column(PGUUID(as_uuid=True), ForeignKey("teams.id"), nullable=True, index=True)
    external_id = Column(String(100), index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    full_name = Column(String(200), nullable=False)
    date_of_birth = Column(DateTime)
    nationality = Column(String(100))
    height = Column(Integer)  # cm
    weight = Column(Integer)  # kg
    position = Column(String(50))
    batting_style = Column(String(20))  # cricket
    bowling_style = Column(String(50))  # cricket
    is_active = Column(Boolean, default=True)
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    sport = relationship("SportModel")
    team = relationship("TeamModel")

    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_player_sport_external"),
    )


# ===========================================
# Pydantic Schemas
# ===========================================

class SportBase(BaseModel):
    code: str
    name: str
    description: str | None = None


class SportCreate(SportBase):
    pass


class SportRead(SportBase):
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CompetitionBase(BaseModel):
    sport_id: UUID
    external_id: str | None = None
    name: str
    short_name: str | None = None
    country: str | None = None
    category: str | None = None
    gender: str | None = None
    season: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    metadata: dict = Field(default_factory=dict)


class CompetitionCreate(CompetitionBase):
    pass


class CompetitionRead(CompetitionBase):
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeamBase(BaseModel):
    sport_id: UUID
    external_id: str | None = None
    name: str
    short_name: str | None = None
    country: str | None = None
    gender: str | None = None
    is_national: bool = False
    venue_id: UUID | None = None
    metadata: dict = Field(default_factory=dict)


class TeamCreate(TeamBase):
    pass


class TeamRead(TeamBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VenueBase(BaseModel):
    sport_id: UUID
    external_id: str | None = None
    name: str
    city: str | None = None
    country: str | None = None
    capacity: int | None = None
    surface: str | None = None
    indoor: bool = True
    altitude: int | None = None
    timezone: str | None = None
    metadata: dict = Field(default_factory=dict)


class VenueCreate(VenueBase):
    pass


class VenueRead(VenueBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MatchBase(BaseModel):
    sport_id: UUID
    competition_id: UUID
    venue_id: UUID | None = None
    external_id: str | None = None
    home_team_id: UUID
    away_team_id: UUID
    match_format: str | None = None
    scheduled_start: datetime
    metadata: dict = Field(default_factory=dict)


class MatchCreate(MatchBase):
    pass


class MatchRead(MatchBase):
    id: UUID
    status: MatchStatus
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    current_period: int | None = None
    home_score: int
    away_score: int
    home_sets_won: int
    away_sets_won: int
    winner_id: UUID | None = None
    match_data: dict
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MatchUpdate(BaseModel):
    status: MatchStatus | None = None
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    current_period: int | None = None
    home_score: int | None = None
    away_score: int | None = None
    home_sets_won: int | None = None
    away_sets_won: int | None = None
    winner_id: UUID | None = None
    match_data: dict | None = None
