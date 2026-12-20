"""Basketball-specific models."""
from __future__ import annotations

from enum import Enum
from uuid import uuid4

from sqlalchemy import JSON, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class BasketballPeriodType(Enum):
    """Basketball period type."""
    QUARTER = "quarter"
    OVERTIME = "overtime"


class BasketballTeamRating(Base):
    """Team rating for basketball match probability calculation."""
    __tablename__ = "basketball_team_ratings"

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
    defense_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    home_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    away_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    first_quarter_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    last_quarter_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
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

    team: Mapped["Team"] = relationship("Team", back_populates="basketball_ratings")  # noqa: F821

    __table_args__ = (
        {"extend_existing": True},
    )

    def update_after_match(self, won: bool, points_for: int, points_against: int) -> None:
        """Update rating after a match using Elo-style update."""
        expected = 1 / (1 + 10 ** ((self.rating - 1500) / 400))
        k = 20 * min(1.0, self.matches_played / 50)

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


class BasketballMatchState(Base):
    """Match state for basketball during a game."""
    __tablename__ = "basketball_match_states"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    current_quarter: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    quarters_to_play: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    max_quarters: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    home_timeouts: Mapped[int] = mapped_column(Integer, default=6, nullable=False)
    away_timeouts: Mapped[int] = mapped_column(Integer, default=6, nullable=False)
    home_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    period_clock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # seconds remaining
    home_possession: Mapped[bool] = mapped_column(default=False, nullable=False)
    shot_clock: Mapped[int] = mapped_column(Integer, default=24, nullable=False)
    is_overtime: Mapped[bool] = mapped_column(default=False, nullable=False)
    shot_attempt: Mapped[str | None] = mapped_column(String(20), nullable=True)
    shot_result: Mapped[str | None] = mapped_column(String(10), nullable=True)

    match: Mapped["Match"] = relationship("Match", back_populates="basketball_state")  # noqa: F821

    __table_args__ = (
        Index("ix_basketball_state_match_quarter", "match_id", "current_quarter", unique=True),
        {"extend_existing": True},
    )

    @property
    def period_label(self) -> str:
        """Get period label (Q1, Q2, etc.)."""
        quarters = ["Q1", "Q2", "Q3", "Q4"]
        if self.current_quarter > 4 and self.is_overtime:
            return f"OT{self.current_quarter - 4}"
        return quarters[self.current_quarter - 1] if 1 <= self.current_quarter <= 4 else str(self.current_quarter)

    def __repr__(self) -> str:
        return f"<BasketballMatchState(match_id={self.match_id}, {self.period_label}, {self.home_score}-{self.away_score})>"


class BasketballSetStats(Base):
    """Statistics for a single basketball quarter."""
    __tablename__ = "basketball_set_stats"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
    )
    quarter: Mapped[int] = mapped_column(Integer, nullable=False)
    points_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    field_goals_made: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    field_goals_attempted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    three_pointers_made: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    three_pointers_attempted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    free_throws_made: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    free_throws_attempted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    offensive_rebounds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    defensive_rebounds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    turnovers: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    steals: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    blocks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    assists: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    personal_fouls: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    match: Mapped["Match"] = relationship("Match", back_populates="basketball_set_stats")  # noqa: F821

    __table_args__ = (
        Index("ix_basketball_stats_match_team_quarter", "match_id", "team_id", "quarter", unique=True),
        {"extend_existing": True},
    )

    @property
    def shooting_pct(self) -> float:
        """Field goal percentage."""
        if self.field_goals_attempted > 0:
            return self.field_goals_made / self.field_goals_attempted
        return 0.0

    @property
    def three_point_pct(self) -> float:
        """Three-point shooting percentage."""
        if self.three_pointers_attempted > 0:
            return self.three_pointers_made / self.three_pointers_attempted
        return 0.0

    @property
    def free_throw_pct(self) -> float:
        """Free throw percentage."""
        if self.free_throws_attempted > 0:
            return self.free_throws_made / self.free_throws_attempted
        return 0.0

    def to_dict(self) -> dict:
        return {
            "quarter": self.quarter,
            "team_id": str(self.team_id),
            "points_won": self.points_won,
            "field_goals_made": self.field_goals_made,
            "field_goals_attempted": self.field_goals_attempted,
            "three_pointers_made": self.three_pointers_made,
            "three_pointers_attempted": self.three_pointers_attempted,
            "free_throws_made": self.free_throws_made,
            "free_throws_attempted": self.free_throws_attempted,
            "offensive_rebounds": self.offensive_rebounds,
            "defensive_rebounds": self.defensive_rebounds,
            "turnovers": self.turnovers,
            "steals": self.steals,
            "blocks": self.blocks,
            "assists": self.assists,
            "personal_fouls": self.personal_fouls,
        }


# Backreferences for relationships
from app.models.match import Match
from app.models.team import Team
