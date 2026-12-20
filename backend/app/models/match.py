"""Match model."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    sport_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    competition_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("competitions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    venue_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("venues.id", ondelete="SET NULL"), nullable=True
    )
    external_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    home_team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    away_team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)
    match_format: Mapped[str | None] = mapped_column(String(50), nullable=True)
    scheduled_start: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    actual_start: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    actual_end: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    current_period: Mapped[int | None] = mapped_column(Integer, nullable=True)
    home_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    home_sets_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_sets_won: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    winner_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True
    )
    match_data: Mapped[dict] = mapped_column("match_data", JSONB, default=dict, nullable=False)
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    # Relationships
    sport: Mapped["Sport"] = relationship("Sport", back_populates="matches")  # noqa: F821
    competition: Mapped["Competition"] = relationship("Competition", back_populates="matches")  # noqa: F821
    venue: Mapped["Venue | None"] = relationship("Venue", back_populates="matches")  # noqa: F821
    home_team: Mapped["Team"] = relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")  # noqa: F821
    away_team: Mapped["Team"] = relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")  # noqa: F821
    winner: Mapped["Team | None"] = relationship("Team", foreign_keys=[winner_id])  # noqa: F821
    participants: Mapped[list["MatchParticipant"]] = relationship("MatchParticipant", back_populates="match")  # noqa: F821
    volleyball_state: Mapped["VolleyballMatchState | None"] = relationship("VolleyballMatchState", back_populates="match", uselist=False)  # noqa: F821
    volleyball_set_stats: Mapped[list["VolleyballSetStats"]] = relationship("VolleyballSetStats", back_populates="match")  # noqa: F821
    volleyball_events: Mapped[list["VolleyballMatchEvent"]] = relationship("VolleyballMatchEvent", back_populates="match")  # noqa: F821
    basketball_state: Mapped["BasketballMatchState | None"] = relationship("BasketballMatchState", back_populates="match", uselist=False)  # noqa: F821
    basketball_set_stats: Mapped[list["BasketballSetStats"]] = relationship("BasketballSetStats", back_populates="match")  # noqa: F821
    cricket_match_state: Mapped["CricketMatchState | None"] = relationship("CricketMatchState", back_populates="match", uselist=False)  # noqa: F821
    cricket_innings: Mapped[list["CricketInnings"]] = relationship("CricketInnings", back_populates="match")  # noqa: F821
    tennis_state: Mapped["TennisMatchState | None"] = relationship("TennisMatchState", back_populates="match", uselist=False)  # noqa: F821
    odds: Mapped[list["Odds"]] = relationship("Odds", back_populates="match")  # noqa: F821
    opportunities: Mapped[list["Opportunity"]] = relationship("Opportunity", back_populates="match")  # noqa: F821

    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_match_sport_external"),
        Index("ix_matches_status_sport", "status", "sport_id"),
    )

    def __repr__(self) -> str:
        return f"<Match(home_team_id='{self.home_team_id}', away_team_id='{self.away_team_id}', status='{self.status}')>"


# Backreferences for relationships
from app.sports.basketball.models import BasketballMatchState, BasketballSetStats
from app.sports.cricket.models import CricketInnings, CricketMatchState
from app.sports.tennis.models import TennisMatchState


class MatchParticipant(Base):
    __tablename__ = "match_participants"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
    )
    is_home: Mapped[bool] = mapped_column(default=False, nullable=False)
    lineup: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    substitutes: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    coach_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="SET NULL"), nullable=True
    )
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    # Relationships
    match: Mapped["Match"] = relationship("Match", back_populates="participants")  # noqa: F821
    team: Mapped["Team"] = relationship("Team", back_populates="match_participants")  # noqa: F821
    coach: Mapped["Player | None"] = relationship("Player", overlaps="match_participants_as_coach")  # noqa: F821

    __table_args__ = (
        UniqueConstraint("match_id", "team_id", name="uq_match_participant"),
    )

    def __repr__(self) -> str:
        return f"<MatchParticipant(match_id='{self.match_id}', team_id='{self.team_id}', is_home={self.is_home})>"
