"""Query parameter schemas for filtering."""

from enum import StrEnum

from fastapi import Query
from pydantic import BaseModel, ConfigDict


class AlertType(StrEnum):
    """Valid alert types."""
    VALUE = "value"
    DANGER = "danger"
    SHARP_MOVEMENT = "sharp_movement"
    WICKET_SHOCK = "wicket_shock"
    SET_SHOCK = "set_shock"
    GAME_SHOCK = "game_shock"


class AlertLevel(StrEnum):
    """Valid alert levels."""
    INFO = "info"
    WARNING = "warning"
    HIGH = "high"
    CRITICAL = "critical"


class AlertFilterParams(BaseModel):
    """Filter parameters for alerts query."""

    alert_type: AlertType | None = Query(None, description="Filter by alert type")
    level: AlertLevel | None = Query(None, description="Filter by alert level")
    acknowledged: bool | None = Query(None, description="Filter by acknowledged status")

    model_config = ConfigDict(from_attributes=True)
