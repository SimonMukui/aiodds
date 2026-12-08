"""Alerts API endpoints."""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, update
from typing import Optional
from uuid import UUID
from datetime import datetime

from app.core.database import get_db
from app.models.alert import Alert
from app.models.opportunity import Opportunity
from app.models.match import Match
from app.schemas.alert import AlertResponse, AlertListResponse, AlertDetailResponse, AlertAcknowledgeRequest


router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=AlertListResponse)
async def list_alerts(
    classification: Optional[str] = Query(None, description="Filter by classification"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    acknowledged: Optional[bool] = Query(None, description="Filter by acknowledged status"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List alerts with filtering and pagination."""
    query = select(Alert).join(Opportunity, Alert.opportunity_id == Opportunity.id).join(Match, Opportunity.match_id == Match.id)

    conditions = []
    if classification:
        conditions.append(Alert.classification == classification)
    if severity:
        conditions.append(Alert.severity == severity)
    if acknowledged is not None:
        conditions.append(Alert.acknowledged == acknowledged)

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
    alert.acknowledged_at = datetime.utcnow()
    alert.acknowledged_by = request.user_id

    await db.commit()
    await db.refresh(alert)

    return AlertResponse.model_validate(alert)