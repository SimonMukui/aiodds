"""Team model."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import Boolean, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    sport_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    external_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    short_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)
    is_national: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    venue_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("venues.id", ondelete="SET NULL"), nullable=True, index=True
    )
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    # Relationships
    sport: Mapped["Sport"] = relationship("Sport", back_populates="teams")  # noqa: F821
    venue: Mapped["Venue | None"] = relationship("Venue", back_populates="teams")  # noqa: F821
    home_matches: Mapped[list["Match"]] = relationship("Match", foreign_keys="Match.home_team_id", back_populates="home_team")  # noqa: F821
    away_matches: Mapped[list["Match"]] = relationship("Match", foreign_keys="Match.away_team_id", back_populates="away_team")  # noqa: F821
    match_participants: Mapped[list["MatchParticipant"]] = relationship("MatchParticipant", back_populates="team")  # noqa: F821
    players: Mapped[list["Player"]] = relationship("Player", back_populates="team")  # noqa: F821
    volleyball_ratings: Mapped[list["VolleyballTeamRating"]] = relationship("VolleyballTeamRating", back_populates="team")  # noqa: F821
    basketball_ratings: Mapped[list["BasketballTeamRating"]] = relationship("BasketballTeamRating", back_populates="team")  # noqa: F821
    cricket_team_ratings: Mapped[list["CricketTeamRating"]] = relationship("CricketTeamRating", back_populates="team")  # noqa: F821

    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_team_sport_external"),
        Index("ix_teams_venue_id", "venue_id"),
    )

    def __repr__(self) -> str:
        return f"<Team(name='{self.name}', sport_id='{self.sport_id}')>"


# Backreferences for relationships
from app.sports.basketball.models import BasketballTeamRating
from app.sports.cricket.models import CricketTeamRating
from app.models.volleyball import VolleyballTeamRating
