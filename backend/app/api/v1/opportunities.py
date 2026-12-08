"""Opportunities API endpoints."""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.models.opportunity import Opportunity
from app.models.match import Match
from app.schemas.opportunity import OpportunityResponse, OpportunityListResponse, OpportunityDetailResponse


router = APIRouter(prefix="/opportunities", tags=["Opportunities"])


@router.get("", response_model=OpportunityListResponse)
async def list_opportunities(
    status: Optional[str] = Query(None, description="Filter by opportunity status"),
    sport: Optional[str] = Query(None, description="Filter by sport"),
    classification: Optional[str] = Query(None, description="Filter by classification"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List opportunities with filtering and pagination."""
    query = select(Opportunity).join(Match)

    conditions = []
    if status:
        conditions.append(Opportunity.status == status)
    if sport:
        conditions.append(Match.sport == sport)
    if classification:
        conditions.append(Opportunity.classification == classification)

    if conditions:
        query = query.where(and_(*conditions))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination
    query = query.order_by(Opportunity.detected_at.desc()).offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)
    opportunities = result.scalars().all()

    # Convert to response
    opportunity_responses = []
    for opp in opportunities:
        opportunity_responses.append(OpportunityResponse.model_validate(opp))

    total_pages = (total + limit - 1) // limit

    return OpportunityListResponse(
        data=opportunity_responses,
        pagination={
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
        },
    )


@router.get("/{opportunity_id}", response_model=OpportunityDetailResponse)
async def get_opportunity(
    opportunity_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed opportunity information."""
    query = select(Opportunity).where(Opportunity.id == opportunity_id)
    result = await db.execute(query)
    opportunity = result.scalar_one_or_none()

    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    return OpportunityDetailResponse.model_validate(opportunity)