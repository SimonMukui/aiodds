"""Pydantic schemas for Opportunity model."""
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class OpportunityDetailResponse(BaseModel):
    """ Detailed opportunity response model. """

    id: UUID
    match_id: UUID
    odds_id: Optional[UUID] = None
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
    handicap: Optional[float] = None
    alert_type: str
    status: str
    detected_at: str
    activated_at: Optional[str] = None
    expired_at: Optional[str] = None
    context: dict
    confidence_score: float
    strength_multiplier: float
    version: int
    created_at: str
    updated_at: str

    model_config = ConfigDict(from_attributes=True)


class OpportunityListResponse(BaseModel):
    """ List response model for opportunities. """

    id: UUID
    match_id: UUID
    market_type: str
    selection: str
    bookmaker: str
    bookmaker_odds: float
    model_implied_odds: float
    expected_value: float
    edge_percentage: float
    optimal_stake: float
    alert_type: str
    status: str
    confidence_score: float
    detected_at: str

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