"""Odds model for all sports."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Odds(Base):
    """Odds data from a bookmaker for a match."""
    __tablename__ = "odds"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    bookmaker: Mapped[str] = mapped_column(String(50), nullable=False)
    market_type: Mapped[str] = mapped_column(String(50), nullable=False)
    selection: Mapped[str] = mapped_column(String(50), nullable=False)
    odds: Mapped[float] = mapped_column(Float, nullable=False)
    handicap: Mapped[float | None] = mapped_column(Float, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    sample_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    margin: Mapped[float | None] = mapped_column(Float, nullable=True)
    raw_data: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)

    match: Mapped["Match"] = relationship("Match", back_populates="odds")  # noqa: F821
    opportunities: Mapped["Opportunity"] = relationship("Opportunity", back_populates="odds", uselist=False)  # noqa: F821

    __table_args__ = (
        Index("ix_odds_match_bookmaker_market", "match_id", "bookmaker", "market_type"),
        Index("ix_odds_match_market_selection", "match_id", "market_type", "selection"),
        Index("ix_odds_timestamp", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Odds({self.bookmaker} {self.market_type}:{self.selection} {self.odds:.2f})>"

    @property
    def implied_probability(self) -> float:
        """Calculate implied probability from decimal odds."""
        if self.odds <= 0:
            return 0.0
        return 1.0 / self.odds

    @property
    def overround(self) -> float:
        """Calculate market margin if applicable."""
        if self.margin is not None:
            return self.margin
        return 0.0


class OddsHistory(Base):
    """Historical odds snapshot for tracking movement."""
    __tablename__ = "odds_history"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    bookmaker: Mapped[str] = mapped_column(String(50), nullable=False)
    market_type: Mapped[str] = mapped_column(String(50), nullable=False)
    selection: Mapped[str] = mapped_column(String(50), nullable=False)
    odds: Mapped[float] = mapped_column(Float, nullable=False)
    change_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)

    match: Mapped["Match"] = relationship("Match")

    __table_args__ = (
        Index("ix_odds_history_match_timestamp", "match_id", "timestamp"),
        Index("ix_odds_history_bookmaker", "bookmaker"),
    )


# Backreference
from app.models.match import Match
