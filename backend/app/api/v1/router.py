"""API v1 router with all endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import websocket
from app.api.v1 import alerts, health, matches, model_predictions, odds, opportunities
from app.core.config import get_settings
from app.core.database import get_db
from app.core.model_loader import get_model_loader, Sport
from app.core.sport_registry import get_registry

api_router = APIRouter()

# Health checks
api_router.include_router(health.router, prefix="/health", tags=["Health"])

# Match endpoints
api_router.include_router(matches.router, prefix="/matches", tags=["Matches"])

# Odds endpoints
api_router.include_router(odds.router, prefix="/odds", tags=["Odds"])

# Opportunities endpoints
api_router.include_router(opportunities.router, prefix="/opportunities", tags=["Opportunities"])

# Alerts endpoints
api_router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])

# WebSocket endpoints
api_router.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])

# Model prediction endpoints
api_router.include_router(model_predictions.router, prefix="/models", tags=["Model Predictions"])

# Info endpoint
@api_router.get("/info", tags=["Info"])
async def api_info():
    settings = get_settings()
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "description": "AI Live Betting Intelligence Platform API",
        "sports": ["volleyball", "basketball", "cricket", "soccer", "baseball"],
        "features": [
            "pre_match_analysis",
            "live_probability_updates",
            "odds_ingestion",
            "value_detection",
            "alerts",
            "backtesting",
        ],
    }
