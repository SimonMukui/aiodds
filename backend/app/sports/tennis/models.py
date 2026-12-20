"""Tennis-specific models and enums.

This module provides tennis-specific schemas and utilities for match state and player ratings.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

from sqlalchemy import JSON, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CourtSurface(Enum):
    """Tennis court surface types."""
    CLAY = "clay"
    GRASS = "grass"
    HARD = "hard"
    CARPET = "carpet"


class TennisMatchState(Base):
    """Match state for tennis during a match."""
    __tablename__ = "tennis_match_states"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    surface_type: Mapped[str] = mapped_column(String(20), default="hard", nullable=False)
    home_player_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    away_player_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    home_games_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_games_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_points_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_points_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_double_faults: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_double_faults: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_aces: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_aces: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_first_serve_pct: Mapped[float] = mapped_column(Float, default=0.65, nullable=False)
    away_first_serve_pct: Mapped[float] = mapped_column(Float, default=0.65, nullable=False)
    break_points_saved: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    break_points_faced: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_break_points_converted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_break_points_converted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_service_games: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_service_games: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_sets_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_sets_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_set: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    sets_won_in_head2head: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    matches_played_in_head2head: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_recent_form: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    away_recent_form: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    home_rating_trend: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    away_rating_trend: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    home_serve_efficiency: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    away_serve_efficiency: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    head_to_head_last_5: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    last_updated: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False
    )

    match: Mapped["Match"] = relationship("Match", back_populates="tennis_state")  # noqa: F821

    __table_args__ = (
        Index("ix_tennis_state_match", "match_id", unique=True),
    )

    @property
    def break_points_converted_pct(self) -> float:
        """Calculate break points conversion percentage."""
        if self.break_points_faced > 0:
            return self.home_break_points_converted / self.break_points_faced if hasattr(self, 'home_break_points_converted') else 0.0
        return 0.0

    def __repr__(self) -> str:
        return f"<TennisMatchState(match_id={self.match_id}, set={self.current_set}, {self.home_points_won}-{self.away_points_won})>"


class TennisPlayerRating(Base):
    """Player rating for tennis match probability calculation."""
    __tablename__ = "tennis_player_ratings"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    player_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="CASCADE"), nullable=False, unique=True, index=True, default=uuid4
    )
    competition_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("competitions.id", ondelete="SET NULL"), nullable=True
    )
    season: Mapped[str | None] = mapped_column(String(10), nullable=True)
    surface_type: Mapped[str] = mapped_column(String(20), default="hard", nullable=False)
    overall_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    first_serve_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    return_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    break_point_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    ace_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    double_fault_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    recent_form: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    form_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    matches_on_surface: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    matches_played: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wins_on_surface: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    win_rate_on_surface: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    ranking_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_ranking: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    player: Mapped["Player"] = relationship("Player", back_populates="tennis_ratings")  # noqa: F821

    __table_args__ = (
        Index("ix_tennis_rating_player_surface", "player_id", "surface_type"),
    )

    def update_after_match(self, won: bool, sets_won: int, games_won: int,
                          double_faults: int = 0, aces: int = 0,
                          break_points_converted: int = 0, break_points_faced: int = 0) -> None:
        """Update rating after a tennis match using Elo-style update."""
        rating = self.overall_rating or 1500.0
        expected = 1 / (1 + 10 ** ((rating - 1500) / 400))
        k = 20 * min(1.0, (self.matches_played or 0) / 50)

        actual = 1.0 if won else 0.0
        new_rating = rating + k * (actual - expected)

        self.overall_rating = max(500, min(2500, new_rating))
        # Increment matches_played and matches_on_surface for every match
        self.matches_played = (self.matches_played or 0) + 1
        self.matches_on_surface = (self.matches_on_surface or 0) + 1
        if won:
            self.wins_on_surface = (self.wins_on_surface or 0) + 1
        self.win_rate_on_surface = self.wins_on_surface / self.matches_played if self.matches_played > 0 else 0.0
        self.ranking_points = (self.ranking_points or 0) + (50 if won else -25)
        self.current_ranking = max(1, 100 - (self.ranking_points // 100))

        # Update surface-specific stats
        self.double_fault_rating = (
            (self.double_fault_rating or 1500.0) * 0.9 + double_faults * 10 * 0.1
        ) if double_faults > 0 else (self.double_fault_rating or 1500.0)
        self.ace_rating = (
            (self.ace_rating or 1500.0) * 0.9 + aces * 10 * 0.1
        ) if aces > 0 else (self.ace_rating or 1500.0)
        self.break_point_rating = (
            (self.break_point_rating or 1500.0) * 0.9 + break_points_converted * 50 * 0.1
        ) if break_points_faced > 0 else (self.break_point_rating or 1500.0)

        # Update recent form
        form = self.recent_form or []
        self.recent_form = (form + [{"result": "W" if won else "L", "games": games_won, "sets": sets_won}])[-10:]


# Backreferences for relationships
from app.models.match import Match
from app.models.player import Player