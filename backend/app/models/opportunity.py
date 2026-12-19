"""Opportunity model for value betting detection."""
from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum as PyEnum
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class OpportunityStatus(PyEnum):
    """Status of an opportunity."""
    DETECTED = "detected"
    ACTIVE = "active"
    STRENGTHENING = "strengthening"
    WEAKENING = "weakening"
    EXPIRED = "expired"
    INVALIDATED = "invalidated"
    RESOLVED = "resolved"


class AlertType(PyEnum):
    """Types of alerts generated."""
    VALUE = "value"
    DANGER = "danger"
    SHARP_MOVEMENT = "sharp_movement"
    WICKET_SHOCK = "wicket_shock"
    SET_SHOCK = "set_shock"
    GAME_SHOCK = "game_shock"


class Opportunity(Base):
    """Detected betting opportunity."""
    __tablename__ = "opportunities"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Reference to source odds
    odds_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("odds.id"), nullable=True
    )

    market_type: Mapped[str] = mapped_column(String(50), nullable=False)
    selection: Mapped[str] = mapped_column(String(50), nullable=False)

    # Model vs market comparison
    model_probability: Mapped[float] = mapped_column(Float, nullable=False)
    model_implied_odds: Mapped[float] = mapped_column(Float, nullable=False)
    bookmaker_odds: Mapped[float] = mapped_column(Float, nullable=False)
    bookmaker_implied_prob: Mapped[float] = mapped_column(Float, nullable=False)

    # Value calculation
    expected_value: Mapped[float] = mapped_column(Float, nullable=False)
    edge_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    optimal_stake: Mapped[float] = mapped_column(Float, nullable=False)
    expected_return: Mapped[float] = mapped_column(Float, nullable=False)

    # Bookmaker info
    bookmaker: Mapped[str] = mapped_column(String(50), nullable=False)
    handicap: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Alert classification
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)

    # Timing
    status: Mapped[str] = mapped_column(String(20), default=OpportunityStatus.DETECTED.value, nullable=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    expired_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Context and metadata
    context: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    strength_multiplier: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    # Version for tracking changes
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Audit
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    match: Mapped["Match"] = relationship("Match", back_populates="opportunities")  # noqa: F821
    odds: Mapped["Odds"] = relationship("Odds", back_populates="opportunities")  # noqa: F821

    __table_args__ = (
        Index("ix_opportunities_match_status", "match_id", "status"),
        Index("ix_opportunities_detection", "detected_at", "alert_type"),
        Index("ix_opportunities_value", "expected_value", "status"),
    )

    def __repr__(self) -> str:
        return f"<Opportunity({self.alert_type} {self.market_type}:{self.selection} EV={self.expected_value:.3f})>"

    @property
    def is_active(self) -> bool:
        """Check if opportunity is currently active."""
        return self.status in (OpportunityStatus.ACTIVE.value, OpportunityStatus.STRENGTHENING.value)

    @property
    def is_validated(self) -> bool:
        """Check if opportunity has been validated."""
        return self.status in (
            OpportunityStatus.ACTIVE.value,
            OpportunityStatus.STRENGTHENING.value,
            OpportunityStatus.WEAKENING.value,
        )

    @property
    def is_resolved(self) -> bool:
        """Check if opportunity is resolved."""
        return self.status in (
            OpportunityStatus.EXPIRED.value,
            OpportunityStatus.INVALIDATED.value,
            OpportunityStatus.RESOLVED.value,
        )

    @property
    def edge_percent(self) -> float:
        """Return the edge percentage for display."""
        return self.edge_percentage

    def get_alert_message(self) -> str:
        """Generate alert message for this opportunity."""
        if self.alert_type == AlertType.VALUE.value:
            return (
                f"Value opportunity detected: {self.bookmaker} "
                f"{self.market_type}:{self.selection} = {self.bookmaker_odds:.2f} "
                f"(model: {self.model_implied_odds:.2f}, edge: {self.edge_percent:.1f}%)"
            )
        if self.alert_type == AlertType.SHARP_MOVEMENT.value:
            return (
                f"Sharp movement: {self.bookmaker} {self.market_type}:{self.selection} "
                f"moved to {self.bookmaker_odds:.2f}"
            )
        if self.alert_type == AlertType.SET_SHOCK.value:
            return (
                f"Set shock detected in match {self.match_id}: "
                f"{self.bookmaker_odds:.2f} for {self.selection}"
            )
        if self.alert_type == AlertType.GAME_SHOCK.value:
            return (
                f"Game shock detected: {self.bookmaker} {self.market_type}:{self.selection} "
                f"at {self.bookmaker_odds:.2f}"
            )
        if self.alert_type == AlertType.WICKET_SHOCK.value:
            return (
                f"Wicket shock in cricket: {self.bookmaker} {self.selection} "
                f"at {self.bookmaker_odds:.2f}"
            )
        return f"Opportunity: {self.bookmaker} {self.market_type}:{self.selection} at {self.bookmaker_odds:.2f}"

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "id": str(self.id),
            "match_id": str(self.match_id),
            "market_type": self.market_type,
            "selection": self.selection,
            "bookmaker": self.bookmaker,
            "bookmaker_odds": self.bookmaker_odds,
            "model_implied_odds": self.model_implied_odds,
            "expected_value": self.expected_value,
            "edge_percentage": self.edge_percentage,
            "optimal_stake": self.optimal_stake,
            "alert_type": self.alert_type,
            "status": self.status,
            "confidence_score": self.confidence_score,
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
        }


# Backreference
from app.models.match import Match
