"""Alerts API endpoints."""

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.alert import Alert
from app.models.match import Match
from app.models.opportunity import Opportunity
from app.schemas.alert import (
    AlertAcknowledgeRequest,
    AlertDetailResponse,
    AlertListResponse,
    AlertResponse,
)
from app.schemas.query import AlertFilterParams

router = APIRouter(prefix="", tags=["Alerts"])


class BulkAcknowledgeRequest(BaseModel):
    """Request for bulk acknowledge."""
    alert_ids: list[UUID]


@router.get("", response_model=AlertListResponse)
async def list_alerts(
    filters: AlertFilterParams = Depends(),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List alerts with filtering and pagination."""
    query = select(Alert).join(Opportunity, Alert.opportunity_id == Opportunity.id).join(Match, Opportunity.match_id == Match.id)

    conditions = []
    if filters and filters.alert_type:
        conditions.append(Alert.alert_type == filters.alert_type.value)
    if filters and filters.level:
        conditions.append(Alert.level == filters.level.value)
    if filters and filters.acknowledged is not None:
        conditions.append(Alert.acknowledged == filters.acknowledged)

    if conditions:
        query = query.where(and_(*conditions))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination
    query = query.order_by(Alert.created_at.desc()).offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)
    alerts = result.scalars().all()

    # Convert to response
    alert_responses = []
    for alert in alerts:
        alert_responses.append(AlertResponse.model_validate(alert))

    total_pages = (total + limit - 1) // limit

    return AlertListResponse(
        data=alert_responses,
        pagination={
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
        },
    )


@router.get("/{alert_id}", response_model=AlertDetailResponse)
async def get_alert(
    alert_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed alert information."""
    query = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(query)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return AlertDetailResponse.model_validate(alert)


@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(
    alert_id: UUID,
    request: AlertAcknowledgeRequest,
    db: AsyncSession = Depends(get_db),
):
    """Acknowledge an alert."""
    query = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(query)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.acknowledged = True
    alert.acknowledged_at = datetime.now(UTC)
    alert.acknowledged_by = request.user_id

    await db.commit()
    await db.refresh(alert)

    return AlertResponse.model_validate(alert)


class BulkAcknowledgeResponse(BaseModel):
    """Response for bulk acknowledge operation."""
    acknowledged_count: int


@router.post("/bulk-acknowledge", response_model=BulkAcknowledgeResponse)
async def bulk_acknowledge_alerts(
    request: BulkAcknowledgeRequest,
    db: AsyncSession = Depends(get_db),
):
    """Bulk acknowledge multiple alerts."""
    query = select(Alert).where(Alert.id.in_(request.alert_ids))
    result = await db.execute(query)
    alerts = result.scalars().all()

    for alert in alerts:
        alert.acknowledged = True
        alert.acknowledged_at = datetime.now(UTC)

    await db.commit()

    return BulkAcknowledgeResponse(acknowledged_count=len(alerts))


@router.get("/unacknowledged/count", response_model=dict)
async def get_unacknowledged_count(
    db: AsyncSession = Depends(get_db),
):
    """Get count of unacknowledged alerts."""
    query = select(func.count()).where(not Alert.acknowledged)
    result = await db.execute(query)
    count = result.scalar() or 0

    return {"count": count}
