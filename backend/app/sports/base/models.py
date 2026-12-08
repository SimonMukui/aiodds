"""Base models and enums for all sports."""

from enum import Enum
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import (
    Column, String, DateTime, Enum as SQLEnum, ForeignKey, Index, UniqueConstraint,
    Integer, Float, Boolean, Text, JSON
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import relationship, declarative_base

from app.core.database import Base


class Sport(str, Enum):
    """Supported sports."""
    VOLLEYBALL = "volleyball"
    BASKETBALL = "basketball"
    CRICKET = "cricket"


class MatchStatus(str, Enum):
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


class MarketStatus(str, Enum):
    """Betting market status."""
    OPEN = "open"
    SUSPENDED = "suspended"
    CLOSED = "closed"
    SETTLED = "settled"


class AlertClassification(str, Enum):
    """Alert classification types."""
    VALUE = "value"
    DANGER = "danger"
    SHARP_MOVEMENT = "sharp_movement"
    WICKET_SHOCK = "wicket_shock"
    SET_SHOCK = "set_shock"
    GAME_SHOCK = "game_shock"


class OpportunityStatus(str, Enum):
    """Opportunity lifecycle status."""
    DETECTED = "detected"
    ACTIVE = "active"
    STRENGTHENING = "strengthening"
    WEAKENING = "weakening"
    EXPIRED = "expired"
    INVALIDATED = "invalidated"
    RESOLVED = "resolved"


class BetOutcome(str, Enum):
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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    description: Optional[str] = None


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
    external_id: Optional[str] = None
    name: str
    short_name: Optional[str] = None
    country: Optional[str] = None
    category: Optional[str] = None
    gender: Optional[str] = None
    season: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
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
    external_id: Optional[str] = None
    name: str
    short_name: Optional[str] = None
    country: Optional[str] = None
    gender: Optional[str] = None
    is_national: bool = False
    venue_id: Optional[UUID] = None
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
    external_id: Optional[str] = None
    name: str
    city: Optional[str] = None
    country: Optional[str] = None
    capacity: Optional[int] = None
    surface: Optional[str] = None
    indoor: bool = True
    altitude: Optional[int] = None
    timezone: Optional[str] = None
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
    venue_id: Optional[UUID] = None
    external_id: Optional[str] = None
    home_team_id: UUID
    away_team_id: UUID
    match_format: Optional[str] = None
    scheduled_start: datetime
    metadata: dict = Field(default_factory=dict)


class MatchCreate(MatchBase):
    pass


class MatchRead(MatchBase):
    id: UUID
    status: MatchStatus
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    current_period: Optional[int] = None
    home_score: int
    away_score: int
    home_sets_won: int
    away_sets_won: int
    winner_id: Optional[UUID] = None
    match_data: dict
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MatchUpdate(BaseModel):
    status: Optional[MatchStatus] = None
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    current_period: Optional[int] = None
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    home_sets_won: Optional[int] = None
    away_sets_won: Optional[int] = None
    winner_id: Optional[UUID] = None
    match_data: Optional[dict] = None