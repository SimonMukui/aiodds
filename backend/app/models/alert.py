"""Alert model for real-time notifications."""
from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum as PyEnum
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AlertLevel(PyEnum):
    """Alert severity level."""
    INFO = "info"
    WARNING = "warning"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(PyEnum):
    """Alert lifecycle status."""
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    SENT = "sent"
    DISMISSED = "dismissed"
    EXPIRED = "expired"


class Alert(Base):
    """Alert for real-time notifications."""
    __tablename__ = "alerts"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Alert classification
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)
    level: Mapped[str] = mapped_column(String(20), default=AlertLevel.INFO.value, nullable=False)

    # Alert content
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Related entities
    opportunity_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("opportunities.id"), nullable=True
    )

    # Lifecycle
    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=AlertStatus.NEW.value, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    acknowledged_by: Mapped[str | None] = mapped_column(String(50), nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    dismissed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Notification channels
    channels: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Context for filtering
    sport_id: Mapped[UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    competition_id: Mapped[UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    bookmaker: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Tracking
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    match: Mapped["Match | None"] = relationship("Match", back_populates=None)  # noqa: F821
    opportunity: Mapped["Opportunity | None"] = relationship("Opportunity", back_populates=None)  # noqa: F821

    __table_args__ = (
        Index("ix_alerts_type_level_status", "alert_type", "level", "status"),
        Index("ix_alerts_match_created", "match_id", "created_at"),
        Index("ix_alerts_sport_status", "sport_id", "status"),
    )

    def __repr__(self) -> str:
        return f"<Alert({self.alert_type} {self.level} {self.title[:50]}...)>"

    @property
    def is_active(self) -> bool:
        """Check if alert is still active."""
        if self.status == AlertStatus.EXPIRED.value:
            return False
        if self.expires_at and datetime.now(UTC) > self.expires_at:
            return False
        return self.status in (AlertStatus.NEW.value, AlertStatus.ACKNOWLEDGED.value, AlertStatus.SENT.value)

    @property
    def is_unresolved(self) -> bool:
        """Check if alert needs attention."""
        return self.status == AlertStatus.NEW.value

    @property
    def can_send(self) -> bool:
        """Check if alert should be sent."""
        return (
            self.status in (AlertStatus.NEW.value, AlertStatus.ACKNOWLEDGED.value)
            or (self.sent_at is None and self.is_active)
        )

    @property
    def urgency_score(self) -> float:
        """Calculate urgency score based on age and level."""
        age_hours = (datetime.now(UTC) - self.created_at).total_seconds() / 3600
        level_multiplier = {
            AlertLevel.CRITICAL.value: 4.0,
            AlertLevel.HIGH.value: 2.0,
            AlertLevel.WARNING.value: 1.5,
            AlertLevel.INFO.value: 1.0,
        }.get(self.level, 1.0)

        decay = max(0.1, 1.0 - (age_hours / 24.0))  # Decay after 24 hours
        return level_multiplier * decay

    def mark_sent(self) -> None:
        """Mark alert as sent."""
        if self.status == AlertStatus.NEW.value:
            self.status = AlertStatus.SENT.value
            self.sent_at = datetime.now(UTC)

    def acknowledge(self, user_id: str) -> None:
        """Acknowledge the alert."""
        self.status = AlertStatus.ACKNOWLEDGED.value
        self.acknowledged_by = user_id
        self.acknowledged_at = datetime.now(UTC)

    def dismiss(self) -> None:
        """Dismiss the alert."""
        self.status = AlertStatus.DISMISSED.value
        self.dismissed_at = datetime.now(UTC)

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "id": str(self.id),
            "alert_type": self.alert_type,
            "level": self.level,
            "title": self.title,
            "message": self.message,
            "details": self.details,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "urgency_score": self.urgency_score,
        }


# Backreference
from app.models.match import Match
