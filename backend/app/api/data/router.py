"""Data ingestion API endpoints."""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel, Field, field_validator

from app.data.ingestion.historical import HistoricalIngestionPipeline, IngestionResult
from app.data.ingestion.live import LiveIngestionPipeline, LiveUpdate
from app.data.ingestion.odds import OddsIngestionPipeline, OddsSnapshot
from app.core.sport_registry import SportCode
from app.core.providers import provider_manager

router = APIRouter(prefix="/data", tags=["data"])


class HistoricalIngestionRequest(BaseModel):
    """Request body for historical ingestion."""
    start_date: datetime
    end_date: datetime
    batch_size: int = Field(default=100, ge=1, le=1000)
    provider_name: Optional[str] = None

    @field_validator("end_date")
    @classmethod
    def validate_date_range(cls, v, info):
        if "start_date" in info.data and v < info.data["start_date"]:
            raise ValueError("end_date must be after start_date")
        # Limit to 365 days
        if (v - info.data.get("start_date", v)).days > 365:
            raise ValueError("Date range cannot exceed 365 days")
        return v


class HistoricalIngestionResponse(BaseModel):
    """Response for historical ingestion."""
    sport: str
    matches_processed: int
    matches_created: int
    matches_updated: int
    events_processed: int
    players_processed: int
    errors: List[str]
    duration_seconds: float


class OddsIngestionRequest(BaseModel):
    """Request body for odds ingestion."""
    match_ids: Optional[List[str]] = None
    days_ahead: int = Field(default=7, ge=1, le=30)


class OddsIngestionResponse(BaseModel):
    """Response for odds ingestion."""
    sport: str
    matches_processed: int
    odds_stored: int
    opportunities_detected: int
    errors: List[str]
    duration_seconds: float


@router.post(
    "/historical/{sport}",
    response_model=HistoricalIngestionResponse,
    summary="Run historical data ingestion"
)
async def run_historical_ingestion(
    sport: SportCode,
    request: HistoricalIngestionRequest,
    background_tasks: BackgroundTasks,
    provider_name: Optional[str] = Query(None, description="Specific provider to use")
):
    """Run historical data ingestion for a sport."""
    pipeline = HistoricalIngestionPipeline(sport)
    result = await pipeline.run(
        start_date=request.start_date,
        end_date=request.end_date,
        batch_size=request.batch_size,
        provider_name=provider_name or request.provider_name,
    )
    return HistoricalIngestionResponse(
        sport=sport.value,
        matches_processed=result.matches_processed,
        matches_created=result.matches_created,
        matches_updated=result.matches_updated,
        events_processed=result.events_processed,
        players_processed=result.players_processed,
        errors=result.errors,
        duration_seconds=result.duration_seconds,
    )


@router.post(
    "/odds/{sport}",
    response_model=OddsIngestionResponse,
    summary="Run odds ingestion"
)
async def run_odds_ingestion(
    sport: SportCode,
    request: OddsIngestionRequest,
    provider_name: Optional[str] = Query(None, description="Specific provider to use")
):
    """Run odds ingestion for a sport."""
    pipeline = OddsIngestionPipeline(sport)
    result = await pipeline.run_once(
        match_ids=request.match_ids,
        days_ahead=request.days_ahead,
    )
    return OddsIngestionResponse(
        sport=sport.value,
        matches_processed=result["matches_processed"],
        odds_stored=result["odds_stored"],
        opportunities_detected=result["opportunities_detected"],
        errors=result["errors"],
        duration_seconds=result["duration_seconds"],
    )


@router.post(
    "/live/start/{sport}",
    summary="Start live ingestion for a sport"
)
async def start_live_ingestion(
    sport: SportCode,
    match_ids: Optional[List[str]] = Query(None, description="Specific match IDs to monitor"),
    interval_seconds: int = Query(default=5, ge=1, le=60, description="Update interval in seconds"),
):
    """Start live data ingestion for a sport."""
    pipeline = LiveIngestionPipeline(sport)
    await pipeline.start(match_ids=match_ids, interval_seconds=interval_seconds)
    return {"message": f"Started live ingestion for {sport.value}", "match_ids": match_ids or "all live matches"}


@router.post(
    "/live/stop/{sport}",
    summary="Stop live ingestion for a sport"
)
async def stop_live_ingestion(sport: SportCode):
    """Stop live data ingestion for a sport."""
    pipeline = LiveIngestionPipeline(sport)
    pipeline.stop()
    return {"message": f"Stopped live ingestion for {sport.value}"}


@router.get(
    "/odds/history/{match_external_id}",
    response_model=List[dict],
    summary="Get odds history for a match"
)
async def get_odds_history(
    match_external_id: str,
    hours_back: int = Query(default=24, ge=1, le=168, description="Hours of history to retrieve")
):
    """Get odds history for a specific match."""
    pipeline = OddsIngestionPipeline(SportCode.VOLLEYBALL)  # Default, should be derived from match
    return await pipeline.get_odds_history(match_external_id, hours_back=hours_back)


@router.get(
    "/providers/health",
    summary="Get provider health overview"
)
async def get_provider_health(sport: Optional[SportCode] = None):
    """Get health status of all providers."""
    from app.core.providers.health import get_health_checker

    checker = get_health_checker()
    if not checker:
        return {"status": "health_checker_not_initialized"}

    metrics = checker.get_metrics()
    health = checker.get_health_status()

    return {
        "providers": [
            {
                "name": m.provider_name,
                "sport": m.sport.value if m.sport else None,
                "status": health.get(f"{m.provider_name}:{m.sport.value if m.sport else 'all'}", "unknown"),
                "total_requests": m.total_requests,
                "success_rate": round(m.success_rate, 4),
                "avg_latency_ms": round(m.avg_latency_ms, 2),
                "last_success": m.last_success.isoformat() if m.last_success else None,
                "last_error": m.last_error,
            }
            for m in metrics
        ]
    }


@router.post(
    "/providers/ingest/{sport}",
    summary="Trigger ingestion from all providers for a sport",
    response_model=dict
)
async def ingest_from_all_providers(
    sport: SportCode,
    ingestion_type: str = Query(default="historical", description="Type of ingestion: historical, odds, or live"),
    days_ahead: int = Query(default=7, ge=1, le=30),
):
    """Trigger ingestion from all configured providers for a sport."""
    providers = provider_manager.get_providers_for_sport(sport)

    results = {"providers": [], "total_matches": 0, "errors": []}

    for provider in providers:
        provider_results = {"name": provider.provider_name, "status": "pending"}

        try:
            if ingestion_type == "historical":
                pipeline = HistoricalIngestionPipeline(sport)
                result: IngestionResult = await pipeline.run(
                    start_date=datetime.utcnow() - timedelta(days=days_ahead),
                    end_date=datetime.utcnow(),
                    provider_name=provider.provider_name,
                )
                provider_results["status"] = "completed"
                provider_results["matches_created"] = result.matches_created
                provider_results["matches_updated"] = result.matches_updated

            elif ingestion_type == "odds":
                pipeline = OddsIngestionPipeline(sport)
                result = await pipeline.run_once(
                    days_ahead=days_ahead,
                )
                provider_results["status"] = "completed"
                provider_results["odds_stored"] = result["odds_stored"]

            elif ingestion_type == "live":
                pipeline = LiveIngestionPipeline(sport)
                await pipeline.start(interval_seconds=10, days_ahead=days_ahead)
                provider_results["status"] = "started"

        except Exception as e:
            provider_results["status"] = "error"
            provider_results["error"] = str(e)
            results["errors"].append(f"{provider.provider_name}: {e}")

        results["providers"].append(provider_results)

    return results