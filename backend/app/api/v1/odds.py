"""Odds API endpoints."""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.models.odds import Odds
from app.models.match import Match
from app.schemas.odds import OddsResponse, OddsListResponse


router = APIRouter(prefix="/odds", tags=["Odds"])


@router.get("", response_model=OddsListResponse)
async def list_odds(
    match_id: Optional[UUID] = Query(None, description="Filter by match ID"),
    bookmaker: Optional[str] = Query(None, description="Filter by bookmaker"),
    market: Optional[str] = Query(None, description="Filter by market"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List odds with filtering and pagination."""
    query = select(Odds).join(Match)

    conditions = []
    if match_id:
        conditions.append(Odds.match_id == match_id)
    if bookmaker:
        conditions.append(Odds.bookmaker == bookmaker)
    if market:
        conditions.append(Odds.market == market)

    if conditions:
        query = query.where(and_(*conditions))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination
    query = query.order_by(Odds.timestamp.desc()).offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)
    odds_list = result.scalars().all()

    # Convert to response
    odds_responses = []
    for odds in odds_list:
        odds_responses.append(OddsResponse.model_validate(odds))

    total_pages = (total + limit - 1) // limit

    return OddsListResponse(
        data=odds_responses,
        pagination={
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
        },
    )