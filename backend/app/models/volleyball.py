"""Volleyball-specific models."""
from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from sqlalchemy import JSON, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class VolleyballRotation(Enum):
    """Volleyball rotation position."""
    POS1 = 1
    POS2 = 2
    POS3 = 3
    POS4 = 4
    POS5 = 5
    POS6 = 6


class VolleyballSetResult(Enum):
    """Volleyball set result type."""
    REGULAR = "regular"
    TIEBREAK = "tiebreak"
    CHAMPIONSHIP = "championship"


class VolleyballMatchState(Base):
    """Match state for volleyball during a set."""
    __tablename__ = "volleyball_match_states"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    current_set: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    sets_to_win: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    max_sets: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    deciding_set_points: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    regular_set_points: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    home_sets_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_sets_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    serving_team_id: Mapped[UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    serve_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_rotation: Mapped[int | None] = mapped_column(Integer, nullable=True)
    away_rotation: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_tiebreak: Mapped[bool] = mapped_column(default=False, nullable=False)
    set_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    home_set_scores: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    away_set_scores: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    home_timeouts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_timeouts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    technical_timeouts_taken: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    home_challenges: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_challenges: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    match: Mapped["Match"] = relationship("Match", back_populates="volleyball_state")

    __table_args__ = (
        Index("ix_volleyball_state_match_set", "match_id", "current_set", unique=True),
    )

    @property
    def set_number(self) -> int:
        """Alias for current_set for backward compatibility."""
        return self.current_set

    def __repr__(self) -> str:
        return f"<VolleyballMatchState(match_id={self.match_id}, set={self.set_number}, {self.home_points}-{self.away_points})>"


class VolleyballSetStats(Base):
    """Statistics for a single volleyball set."""
    __tablename__ = "volleyball_set_stats"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
    )
    set_number: Mapped[int] = mapped_column(Integer, nullable=False)
    points_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    points_lost: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attacks_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attacks_kills: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attacks_errors: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attacks_blocked: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    serves_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    serves_aces: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    serves_errors: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    receptions_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    receptions_perfect: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    receptions_good: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    receptions_poor: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reception_errors: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    blocks_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    blocks_kills: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    blocks_touches: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    digs_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    digs_excellent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    digs_good: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rotation_stats: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    winner: Mapped[str | None] = mapped_column(String(10), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    match: Mapped["Match"] = relationship("Match", back_populates="volleyball_set_stats")

    __table_args__ = (
        Index("ix_volleyball_stats_match_team_set", "match_id", "team_id", "set_number", unique=True),
    )

    @property
    def is_home_win(self) -> bool | None:
        if self.winner == "home":
            return True
        if self.winner == "away":
            return False
        return None

    def to_dict(self) -> dict:
        return {
            "set_number": self.set_number,
            "team_id": str(self.team_id),
            "points_won": self.points_won,
            "points_lost": self.points_lost,
            "attacks_total": self.attacks_total,
            "attacks_kills": self.attacks_kills,
            "attacks_errors": self.attacks_errors,
            "attacks_blocked": self.attacks_blocked,
            "serves_total": self.serves_total,
            "serves_aces": self.serves_aces,
            "serves_errors": self.serves_errors,
            "receptions_total": self.receptions_total,
            "receptions_perfect": self.receptions_perfect,
            "receptions_good": self.receptions_good,
            "receptions_poor": self.receptions_poor,
            "reception_errors": self.reception_errors,
            "blocks_total": self.blocks_total,
            "blocks_kills": self.blocks_kills,
            "blocks_touches": self.blocks_touches,
            "digs_total": self.digs_total,
            "digs_excellent": self.digs_excellent,
            "digs_good": self.digs_good,
            "rotation_stats": self.rotation_stats,
            "winner": self.winner,
            "duration_seconds": self.duration_seconds,
        }


class VolleyballMatchEvent(Base):
    """Individual event in a volleyball match."""
    __tablename__ = "volleyball_match_events"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    period: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    timestamp_seconds: Mapped[int] = mapped_column(default=0, nullable=False)
    team: Mapped[str | None] = mapped_column(String(10), nullable=True)
    player_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    details: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)

    # Composite index for common queries
    __table_args__ = (
        Index("ix_volleyball_events_match_period", "match_id", "period"),
        Index("ix_volleyball_events_type", "event_type"),
    )

    match: Mapped["Match"] = relationship("Match", back_populates="volleyball_events")

    @property
    def point_value(self) -> int | None:
        """Get the point value if this is a scoring event."""
        if self.event_type in ("point", "set"):
            return 1
        return None


class VolleyballTeamRating(Base):
    """Team rating for volleyball match probability calculation."""
    __tablename__ = "volleyball_team_ratings"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    competition_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("competitions.id", ondelete="SET NULL"), nullable=True
    )
    season: Mapped[str | None] = mapped_column(String(10), nullable=True)
    overall_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    attack_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    serve_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    block_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    reception_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    defense_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    home_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    away_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    first_set_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    deciding_set_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    rotation_ratings: Mapped[dict] = mapped_column("rotation_ratings", JSON, default=dict, nullable=False)
    recent_form: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    form_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    matches_analyzed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rating_confidence: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)

    # Legacy fields for backward compatibility
    rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    volatility: Mapped[float] = mapped_column(Float, default=200.0, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    matches_played: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    losses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    team: Mapped["Team"] = relationship("Team", back_populates="volleyball_ratings")  # noqa: F821

    def update_after_match(self, won: bool, points_for: int, points_against: int) -> None:
        """Update rating after a match using Elo-style update."""
        expected = 1 / (1 + 10 ** ((self.rating - 1500) / 400))
        k = 32 * min(1.0, self.matches_played / 50)

        actual = 1.0 if won else 0.0
        new_rating = self.rating + k * (actual - expected)

        self.rating = new_rating
        self.volatility = max(50, min(400, self.volatility + abs(actual - expected) * 10))
        self.confidence = min(1.0, self.confidence + 0.1)
        self.matches_played += 1
        if won:
            self.wins += 1
        else:
            self.losses += 1
        self.win_rate = self.wins / self.matches_played if self.matches_played > 0 else 0.0


# Backreferences for relationships
from app.models.match import Match
from app.models.team import Team
