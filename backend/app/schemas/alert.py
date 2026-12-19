"""Pydantic schemas for Alert model."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AlertResponse(BaseModel):
    """Response model for a single alert."""

    id: UUID
    alert_type: str
    level: str
    title: str
    message: str
    details: dict
    status: str
    created_at: datetime
    sent_at: datetime | None = None
    acknowledged: bool = False
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class AlertListResponse(BaseModel):
    """List response model for alerts."""

    data: list[AlertResponse]
    pagination: dict

    model_config = ConfigDict(from_attributes=True)


class AlertDetailResponse(BaseModel):
    """Detailed alert response model."""

    id: UUID
    alert_type: str
    level: str
    title: str
    message: str
    details: dict
    status: str
    created_at: datetime
    sent_at: datetime | None = None
    acknowledged: bool = False
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

class AlertAcknowledgeRequest(BaseModel):
    """Request model for acknowledging an alert."""

    user_id: str
