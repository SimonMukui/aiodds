"""Model prediction API endpoints for baseline models.

Provides prediction endpoints for all supported sports:
- GET /api/v1/models/{sport}/predict
- GET /api/v1/models/{sport}/info
"""

import time

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.model_loader import get_model_loader, Sport
from app.core.prediction_metrics import record_prediction_request, PredictionStatus
from app.core.sport_registry import get_registry
from app.core.anomaly_detection import (
    get_anomaly_detector,
    record_prediction_anomaly,
    PredictionAnomalyType,
    PredictionAnomaly,
)

router = APIRouter(prefix="", tags=["Model Predictions"])


@router.get("/{sport}/predict", tags=["Predict"])
async def predict_match(
    sport: str,
    db: AsyncSession = Depends(get_db),
):
    """Predict match outcome probabilities for a given sport.

    Uses the BaselineModelLoader to load the appropriate pre-trained
    logistic regression model and return home win / away win probabilities.

    Path params:
        sport: One of volleyball, basketball, cricket, soccer, baseball

    Returns:
        Dictionary with home_win_prob, away_win_prob,
        model_implied_odds, confidence, and match_id (empty by default).
    """
    # Validate sport
    try:
        sport_enum = Sport(sport.lower())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid sport: {sport}. Must be one of: {', '.join([s.value for s in Sport])}",
        )

    model_loader = get_model_loader()
    model = model_loader.load_model(sport_enum, version="v1")

    if model is None:
        raise HTTPException(
            status_code=503,
            detail=f"Model not available for sport: {sport}. "
                   f"Please ensure the model has been trained and saved.",
        )

    # Get model info
    model_info = model_loader.get_model_info(sport_enum, version="v1")

    # Get feature names from model metadata
    feature_names = model.feature_names

    # For now, return a response with the model info and default probabilities
    # In a full implementation, this would accept feature parameters
    home_win_prob = 0.5
    away_win_prob = 0.5
    model_implied_odds = 1.0
    confidence = "medium"

    # Calculate implied odds if probabilities are valid
    if home_win_prob > 0 and away_win_prob > 0:
        model_implied_odds = away_win_prob / home_win_prob

    # Detect anomalies for this prediction
    anomaly_detector = get_anomaly_detector()
    # Use 0.0 as placeholder since actual latency will be measured by middleware
    # Must set latency_ms before calling detect_all_anomalies
    latency_ms = 0.0
    anomalies = anomaly_detector.detect_all_anomalies(
        sport=sport,
        probability=home_win_prob,
        latency_ms=latency_ms,
        confidence=confidence,
        model_version=model_info.get("version", "v1") if model_info else "v1",
        request_id=f"{sport}_{int(time.time()*1000)}",
    )

    # Record any detected anomalies
    for anomaly in anomalies:
        record_prediction_anomaly(anomaly)

    # Record prediction metrics
    record_prediction_request(
        sport=sport,
        model_version=model_info.get("version", "v1") if model_info else "v1",
        status=PredictionStatus.SUCCESS,
        latency_ms=latency_ms,
        features_count=len(feature_names) if feature_names else None,
    )

    return {
        "sport": sport,
        "model_version": model_info.get("version", "v1") if model_info else "v1",
        "feature_count": model_info.get("feature_count", len(feature_names)) if model_info else len(feature_names),
        "home_win_prob": round(home_win_prob, 4),
        "away_win_prob": round(away_win_prob, 4),
        "model_implied_odds": round(model_implied_odds, 4),
        "confidence": confidence,
        "match_id": "",
    }


@router.get("/{sport}/info", tags=["Info"])
async def get_model_info(
    sport: str,
    db: AsyncSession = Depends(get_db),
):
    """Get metadata about a baseline model for a given sport.

    Path params:
        sport: One of volleyball, basketball, cricket, soccer, baseball

    Returns:
        Dictionary with model version, feature count, and loading status.
    """
    # Validate sport
    try:
        sport_enum = Sport(sport.lower())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid sport: {sport}. Must be one of: {', '.join([s.value for s in Sport])}",
        )

    model_loader = get_model_loader()
    model_info = model_loader.get_model_info(sport_enum, version="v1")

    if model_info is None:
        raise HTTPException(
            status_code=404,
            detail=f"Model not loaded for sport: {sport}. "
                   f"The model may not be trained or available.",
        )

    # Detect anomalies for this info request
    anomaly_detector = get_anomaly_detector()
    # Info requests don't have probability/confidence, but we can check latency
    # Use 0.0 as placeholder since actual latency will be measured by middleware
    anomalies = anomaly_detector.detect_all_anomalies(
        sport=sport,
        latency_ms=0.0,
        model_version=model_info.get("version", "v1") if model_info else "v1",
        request_id=f"{sport}_{int(time.time()*1000)}",
    )

    # Record any detected anomalies
    for anomaly in anomalies:
        record_prediction_anomaly(anomaly)

    # Record prediction metrics for info request
    latency_ms = 0.0  # Would measure actual request latency in full implementation
    record_prediction_request(
        sport=sport,
        model_version=model_info.get("version", "v1") if model_info else "v1",
        status=PredictionStatus.SUCCESS,
        latency_ms=latency_ms,
    )

    return {
        "sport": sport,
        "model_version": model_info.get("version"),
        "feature_count": model_info.get("feature_count"),
        "last_loaded_at": model_info.get("last_loaded_at"),
        "is_loaded": model_info.get("is_loaded", False),
        "feature_schema_version": model_info.get("feature_schema_version"),
    }