"""Pydantic schemas for Opportunity model."""
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class OpportunityDetailResponse(BaseModel):
    """ Detailed opportunity response model. """

    id: UUID
    match_id: UUID
    odds_id: UUID | None = None
    market_type: str
    selection: str
    model_probability: float
    model_implied_odds: float
    bookmaker_odds: float
    bookmaker_implied_prob: float
    expected_value: float
    edge_percentage: float
    optimal_stake: float
    expected_return: float
    bookmaker: str
    handicap: float | None = None
    alert_type: str
    status: str
    detected_at: datetime | str
    activated_at: datetime | str | None = None
    expired_at: datetime | str | None = None
    context: dict[str, Any] = {}
    confidence_score: float
    strength_multiplier: float
    version: int
    created_at: datetime | str
    updated_at: datetime | str

    model_config = ConfigDict(from_attributes=True)


class OpportunityResponse(BaseModel):
    """ Base opportunity response model. """

    id: UUID
    match_id: UUID
    market_type: str
    selection: str
    bookmaker: str
    bookmaker_odds: float
    model_implied_odds: float
    expected_value: float
    edge_percentage: float
    alert_type: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class OpportunityListResponse(BaseModel):
    """ Response schema for a list of opportunities with pagination. """
    data: list[OpportunityResponse]
    pagination: dict[str, Any] = {}

    model_config = ConfigDict(from_attributes=True)
