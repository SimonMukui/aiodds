"""User model for authentication and authorization."""
from sqlalchemy import String, Boolean, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timedelta
from uuid import uuid4
from enum import Enum as PyEnum

from app.core.database import Base


class UserRole(PyEnum):
    """User roles in the system."""
    ADMIN = "admin"
    TRADER = "trader"
    ANALYST = "analyst"
    VIEWER = "viewer"


class User(Base):
    """User for authentication and authorization."""
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )

    # Authentication
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True, index=True)
    password_hash: Mapped[str | None] = mapped_column(String, nullable=True)

    # OAuth support
    oauth_provider: Mapped[str | None] = mapped_column(String(50), nullable=True)
    oauth_subject: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)

    # Profile
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)

    # Authorization
    role: Mapped[str] = mapped_column(String(20), default=UserRole.VIEWER.value, nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(default=False, nullable=False)

    # API keys
    api_key: Mapped[str | None] = mapped_column(String, nullable=True)
    api_key_active: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Session management
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    login_count: Mapped[int] = mapped_column(default=0, nullable=False)

    # Preferences
    preferences: Mapped[dict] = mapped_column("preferences", String, nullable=True, default={})

    # Alert preferences
    notify_on_value_opportunities: Mapped[bool] = mapped_column(default=True, nullable=False)
    notify_on_sharp_movements: Mapped[bool] = mapped_column(default=True, nullable=False)
    notify_on_set_shocks: Mapped[bool] = mapped_column(default=False, nullable=False)
    notify_on_game_shocks: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Tokens
    refresh_token: Mapped[str | None] = mapped_column(String, nullable=True)
    refresh_token_expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("ix_users_email", "email"),
    )

    def __repr__(self) -> str:
        return f"<User({self.email})>"

    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN.value

    @property
    def is_trader(self) -> bool:
        return self.role in (UserRole.ADMIN.value, UserRole.TRADER.value, UserRole.ANALYST.value)

    @property
    def can_view_alerts(self) -> bool:
        return self.role in (UserRole.ADMIN.value, UserRole.TRADER.value, UserRole.ANALYST.value, UserRole.VIEWER.value)

    @property
    def can_place_bets(self) -> bool:
        """Check if user can auto-place bets (disabled by design)."""
        return False  # Never auto-place bets per requirements

    @property
    def has_valid_api_key(self) -> bool:
        """Check if user has valid API key."""
        if not self.api_key or not self.api_key_active:
            return False
        if self.refresh_token_expires_at and datetime.utcnow() > self.refresh_token_expires_at:
            return False
        return True

    def generate_api_key(self) -> str:
        """Generate a new API key."""
        import secrets
        import base64
        self.api_key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
        self.api_key_active = True
        self.refresh_token = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
        self.refresh_token_expires_at = datetime.utcnow() + timedelta(days=30)
        return self.api_key

    def invalidate_api_key(self) -> None:
        """Invalidate the current API key."""
        self.api_key = None
        self.api_key_active = False

    @property
    def full_email(self) -> str:
        """Get full email identifier."""
        return self.email

    def has_notified_type(self, alert_type: str) -> bool:
        """Check if user wants notifications for this alert type."""
        if alert_type == "value":
            return self.notify_on_value_opportunities
        elif alert_type == "sharp_movement":
            return self.notify_on_sharp_movements
        elif alert_type == "set_shock":
            return self.notify_on_set_shocks
        elif alert_type == "game_shock":
            return self.notify_on_game_shocks
        return True