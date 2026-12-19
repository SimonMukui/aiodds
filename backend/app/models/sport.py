"""Sport model."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import Boolean, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Sport(Base):
    __tablename__ = "sports"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    # Relationships
    competitions: Mapped[list["Competition"]] = relationship("Competition", back_populates="sport")  # noqa: F821
    venues: Mapped[list["Venue"]] = relationship("Venue", back_populates="sport")  # noqa: F821
    teams: Mapped[list["Team"]] = relationship("Team", back_populates="sport")  # noqa: F821
    players: Mapped[list["Player"]] = relationship("Player", back_populates="sport")  # noqa: F821
    matches: Mapped[list["Match"]] = relationship("Match", back_populates="sport")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Sport(code='{self.code}', name='{self.name}')>"
