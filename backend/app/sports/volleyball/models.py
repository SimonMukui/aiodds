"""Volleyball-specific models and enums.

This module provides volleyball-specific schemas and utilities.
Database models are defined in app.models.volleyball to avoid duplication.
"""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class VolleyballSetStatus(StrEnum):
    """Volleyball set status."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"


# ===========================================
# Pydantic Schemas (for API responses)
# ===========================================

class VolleyballSetStatusSchema(BaseModel):
    """Schema for set status responses."""
    status: VolleyballSetStatus = VolleyballSetStatus.NOT_STARTED
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
