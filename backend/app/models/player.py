"""Player model."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.match import MatchParticipant
    from app.models.sport import Sport
    from app.models.team import Team
    from app.sports.tennis.models import TennisPlayerRating


class Player(Base):
    __tablename__ = "players"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    sport_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True
    )
    external_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    date_of_birth: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    nationality: Mapped[str | None] = mapped_column(String(100), nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weight: Mapped[int | None] = mapped_column(Integer, nullable=True)
    position: Mapped[str | None] = mapped_column(String(50), nullable=True)
    batting_style: Mapped[str | None] = mapped_column(String(20), nullable=True)
    bowling_style: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False
    )

    # Relationships
    sport: Mapped["Sport"] = relationship("Sport", back_populates="players")
    team: Mapped["Team | None"] = relationship("Team", back_populates="players")
    match_participants_as_coach: Mapped[list["MatchParticipant"]] = relationship(
        "MatchParticipant", foreign_keys="MatchParticipant.coach_id"
    )
    tennis_ratings: Mapped["TennisPlayerRating | None"] = relationship(
        "TennisPlayerRating", back_populates="player", uselist=False
    )

    __table_args__ = (
        UniqueConstraint("sport_id", "external_id", name="uq_player_sport_external"),
        Index("ix_players_team_id", "team_id"),
    )

    def __repr__(self) -> str:
        return f"<Player(name='{self.full_name}', sport_id='{self.sport_id}')>"