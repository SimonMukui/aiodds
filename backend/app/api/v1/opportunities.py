"""Opportunities API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.match import Match
from app.models.opportunity import Opportunity
from app.models.sport import Sport
from app.schemas.opportunity import (
    OpportunityDetailResponse,
    OpportunityListResponse,
    OpportunityResponse,
)

router = APIRouter(prefix="", tags=["Opportunities"])


@router.get("", response_model=OpportunityListResponse)
async def list_opportunities(
    status: str | None = Query(None, description="Filter by opportunity status"),
    sport: str | None = Query(None, description="Filter by sport"),
    alert_type: str | None = Query(None, description="Filter by alert type"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List opportunities with filtering and pagination."""
    query = select(Opportunity).join(Match).join(Match.sport)

    conditions = []
    if status:
        conditions.append(Opportunity.status == status)
    if sport:
        conditions.append(Sport.code == sport)
    if alert_type:
        conditions.append(Opportunity.alert_type == alert_type)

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
