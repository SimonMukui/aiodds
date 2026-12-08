# -*- coding: utf-8 -*-
"""Pydantic schemas for odds endpoints.

Defines response models used by app/api/v1/odds.py.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.odds import Odds


class OddsResponse(BaseModel):
    """Response model for a single odds entry."""
    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)

    id: UUID
    match_id: UUID
    bookmaker: str
    market_type: str
    selection: str
    odds: float
    handicap: Optional[float] = None
    timestamp: datetime
    sample_size: Optional[int] = None
    margin: Optional[float] = None
    raw_data: Optional[Dict] = None
    created_at: datetime
    implied_probability: float
    overround: float

    @classmethod
    def from_odds(cls, odds: Odds) -> "OddsResponse":
        """Create response model from SQLAlchemy Odds instance."""
        return cls(
            id=odds.id,
            match_id=odds.match_id,
            bookmaker=odds.bookmaker,
            market_type=odds.market_type,
            selection=odds.selection,
            odds=odds.odds,
            handicap=odds.handicap,
            timestamp=odds.timestamp,
            sample_size=odds.sample_size,
            margin=odds.margin,
            raw_data=odds.raw_data,
            created_at=odds.created_at,
            implied_probability=odds.implied_probability,
            overround=odds.overround,
        )


class Pagination(BaseModel):
    """Pagination metadata."""
    page: int
    limit: int
    total: int
    total_pages: int


class OddsListResponse(BaseModel):
    """Response model for list of odds with pagination."""
    data: List[OddsResponse]
    pagination: Pagination

    @classmethod
    def from_odds_list(cls, odds_list: List[Odds], total: int, page: int, limit: int) -> "OddsListResponse":
        """Create response model from list of odds and pagination info."""
        total_pages = (total + limit - 1) // limit
        pagination = Pagination(
            page=page,
            limit=limit,
            total=total,
            total_pages=total_pages,
        )
        odds_responses = [OddsResponse.from_odds(odds) for odds in odds_list]
        return cls(data=odds_responses, pagination=pagination)
