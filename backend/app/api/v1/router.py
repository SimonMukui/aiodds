"""API v1 router with all endpoints."""

from fastapi import APIRouter

from app.api.v1 import health
from app.api.v1 import matches
from app.api.v1 import odds
from app.api.v1 import opportunities
from app.api.v1 import alerts
from app.api import websocket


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

# Info endpoint
@api_router.get("/info", tags=["Info"])
async def api_info():
    from app.core.config import get_settings
    settings = get_settings()
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "description": "AI Live Betting Intelligence Platform API",
        "sports": ["volleyball", "basketball", "cricket"],
        "features": [
            "pre_match_analysis",
            "live_probability_updates",
            "odds_ingestion",
            "value_detection",
            "alerts",
            "backtesting",
        ],
    }