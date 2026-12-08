"""Matches API endpoints."""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.models.match import Match
from app.models.team import Team
from app.models.competition import Competition
from app.schemas.match import MatchResponse, MatchListResponse, MatchDetailResponse


router = APIRouter(prefix="/matches", tags=["Matches"])


@router.get("", response_model=MatchListResponse)
async def list_matches(
    status: Optional[str] = Query(None, description="Filter by match status"),
    sport: Optional[str] = Query(None, description="Filter by sport"),
    search: Optional[str] = Query(None, description="Search in team/competition names"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List matches with filtering and pagination."""
    query = select(Match).join(Team, Match.home_team_id == Team.id).join(Team, Match.away_team_id == Team.id).join(Competition)

    conditions = []
    if status:
        conditions.append(Match.status == status)
    if sport:
        conditions.append(Match.sport == sport)
    if search:
        search_term = f"%{search}%"
        conditions.append(
            or_(
                Team.name.ilike(search_term),
                Competition.name.ilike(search_term),
            )
        )

    if conditions:
        query = query.where(and_(*conditions))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination
    query = query.order_by(Match.scheduled_start.desc()).offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)
    matches = result.scalars().all()

    # Convert to response
    match_responses = []
    for match in matches:
        match_responses.append(MatchResponse.model_validate(match))

    total_pages = (total + limit - 1) // limit

    return MatchListResponse(
        data=match_responses,
        pagination={
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
        },
    )


@router.get("/{match_id}", response_model=MatchDetailResponse)
async def get_match(
    match_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed match information."""
    query = select(Match).where(Match.id == match_id)
    result = await db.execute(query)
    match = result.scalar_one_or_none()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    return MatchDetailResponse.model_validate(match)