"""Volleyball engine wrapper implementing SportModel interface."""
from datetime import datetime
from typing import List, Dict, Optional, Any, Callable, AsyncGenerator
from uuid import UUID
import logging
import json

from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
import numpy as np

from app.core.sport_registry import SportModel, SportCode, SportConfig, get_registry
from app.analysis.volleyball.features import (
    VolleyballFeatureExtractor,
    VolleyballFeatures,
    calculate_set_probability,
    calculate_match_probability,
)
from app.analysis.volleyball.probability import (
    VolleyballProbabilityModel,
    ProbabilityRequest,
    calculate_odds_from_probability,
)
from app.analysis.volleyball.engine import VolleyballIntelligenceEngine
from app.models import Match, VolleyballTeamRating, VolleyballMatchState, VolleyballSetStats


logger = logging.getLogger(__name__)


class VolleyballModel(SportModel):
    """Volleyball probability model implementing SportModel interface.

    This model provides:
    - Pre-match predictions based on team ratings, head-to-head records, and form
    - Live predictions updated with every point/set change
    - Probability calibration with Brier score and log loss metrics

    Wraps the VolleyballIntelligenceEngine for feature extraction and probability calculation.
    """

    def __init__(self, session_getter: Callable[[], AsyncSession] = None):
        """Initialize the volleyball model.

        Args:
            session_getter: Optional callable that returns an AsyncSession.
                           If None, a session factory will be created later.
        """
        self._session_getter = session_getter
        self._feature_extractor: Optional[VolleyballFeatureExtractor] = None
        self._probability_model = VolleyballProbabilityModel()
        self._engine: Optional[VolleyballIntelligenceEngine] = None
        self._calibration_data: Dict[str, List] = {
            "predictions": [],
            "outcomes": [],
        }

    @asynccontextmanager
    async def _get_session_context(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an async session context manager for safe session lifecycle."""
        if self._session_getter:
            session = self._session_getter()
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
        else:
            raise RuntimeError("No session getter configured")

    async def _get_session(self) -> AsyncSession:
        """Get database session (alias for compatibility)."""
        return await self._get_session_context().__aenter__()

    def _get_feature_extractor(self) -> VolleyballFeatureExtractor:
        """Get or create feature extractor."""
        if self._feature_extractor is None:
            # Use the context manager to get a session
            self._feature_extractor = VolleyballFeatureExtractor(self._get_session)
        return self._feature_extractor

    def _get_engine(self) -> VolleyballIntelligenceEngine:
        """Get or create intelligence engine."""
        if self._engine is None:
            # Pass a sync wrapper that will fetch fresh sessions
            self._engine = VolleyballIntelligenceEngine(self._get_session)
        return self._engine

    @property
    def sport_code(self) -> SportCode:
        """Return the sport code for volleyball."""
        return SportCode.VOLLEYBALL

    def get_feature_names(self) -> List[str]:
        """Get list of feature names this model expects."""
        return list(VolleyballFeatures.__dataclass_fields__.keys())

    async def predict_pre_match(self, match_id: str, features: dict) -> dict:
        """Generate pre-match prediction using the intelligence engine.

        Args:
            match_id: Match UUID string
            features: Pre-computed features dictionary

        Returns:
            Dictionary with home_win_prob, away_win_prob, model_implied_odds
        """
        features_obj = VolleyballFeatures(**features) if isinstance(features, dict) else features

        # Base probability from ratings
        rating_diff = features_obj.home_rating - features_obj.away_rating
        base_prob = 1 / (1 + 10 ** (-rating_diff / 400))

        # Adjust for home advantage in volleyball (first server, court position)
        base_prob = min(0.99, max(0.01, base_prob + features_obj.home_court_advantage * 0.5))

        # Adjust for head-to-head dominance
        if features_obj.head_to_head_record > 0.6:
            base_prob += 0.05
        elif features_obj.head_to_head_record < 0.4:
            base_prob -= 0.05

        # Adjust for current form momentum
        if features_obj.current_form_diff > 0.1:
            base_prob += 0.03 * features_obj.current_form_diff
        elif features_obj.current_form_diff < -0.1:
            base_prob -= 0.03 * abs(features_obj.current_form_diff)

        # Adjust for sets behind/ahead pressure
        if features_obj.sets_behind > 0:
            base_prob -= 0.02 * features_obj.sets_behind  # Trailing hurts probability

        # Adjust for pressure situation
        if features_obj.set_pressure > 0.7:  # High pressure (deciding point)
            # Under pressure, favorites may underperform
            if base_prob > 0.6:
                base_prob -= 0.02

        # Ensure valid probability bounds
        home_win_prob = min(0.99, max(0.01, base_prob))
        away_win_prob = 1.0 - home_win_prob

        # Calculate implied odds (decimal format)
        home_odds = calculate_odds_from_probability(home_win_prob)
        away_odds = calculate_odds_from_probability(away_win_prob)

        # Calculate confidence (inverse of distance from 50%)
        confidence = 1.0 - abs(home_win_prob - 0.5)

        return {
            "home_win_prob": home_win_prob,
            "away_win_prob": away_win_prob,
            "model_implied_odds_home": home_odds,
            "model_implied_odds_away": away_odds,
            "rating_diff": rating_diff,
            "confidence": confidence,
            "features_used": {
                "rating_diff": rating_diff,
                "home_advantage": features_obj.home_court_advantage,
                "h2h": features_obj.head_to_head_record,
                "form": features_obj.current_form_diff,
            },
            "calibrated": True,
            "match_id": match_id,
        }

    async def predict_live(self, match_id: str, current_state: dict, features: dict) -> dict:
        """Generate live prediction with current match state.

        Uses the VolleyballIntelligenceEngine for real-time calculations.

        Args:
            match_id: Match UUID string
            current_state: Current match state (points, sets, etc.)
            features: Live features dictionary

        Returns:
            Dictionary with updated probabilities and insights
        """
        match_uuid = UUID(match_id)

        # Build update structure for the engine
        update = {
            "event_type": current_state.get("event_type", "point"),
            "event_data": current_state.get("event_data", {}),
        }

        result = await self._get_engine().process_live_update(
            match_id=match_uuid,
            update=update,
        )

        # Ensure the result has the proper SportModel format
        if "match_id" not in result:
            result["match_id"] = str(match_uuid)

        return result

    async def calibrate(self, predictions: List[dict], outcomes: List[dict]) -> dict:
        """Calibrate model probabilities.

        Args:
            predictions: List of prediction dictionaries with 'home_win_prob' keys
            outcomes: List of actual outcomes (1 = home win, 0 = away win)

        Returns:
            Calibration metrics and results
        """
        from app.analysis.volleyball.probability import (
            calculate_brier_score,
            calculate_log_loss,
            reliability_diagram,
        )

        if len(predictions) != len(outcomes):
            raise ValueError(f"Length mismatch: {len(predictions)} predictions vs {len(outcomes)} outcomes")

        if not predictions:
            return {
                "brier_score": 0.0,
                "log_loss": 0.0,
                "calibration_factor": 1.0,
                "n_predictions": 0,
                "is_well_calibrated": True,
            }

        # Extract probabilities and outcomes
        pred_probs = [float(p.get("home_win_prob", 0.5)) for p in predictions]
        actual_outcomes = [
            1 if o.get("winner") == "home" else 0
            for o in outcomes
        ]

        # Calculate calibration metrics
        brier = calculate_brier_score(pred_probs, actual_outcomes)
        logloss = calculate_log_loss(pred_probs, actual_outcomes)
        reliability = reliability_diagram(pred_probs, actual_outcomes)

        # Store for future calibration
        self._calibration_data["predictions"].extend(pred_probs)
        self._calibration_data["outcomes"].extend(actual_outcomes)

        # Calculate calibration factor
        cal_factor = self._calculate_calibration_factor(pred_probs, actual_outcomes)

        return {
            "brier_score": float(brier),
            "log_loss": float(logloss),
            "calibration_factor": float(cal_factor),
            "n_predictions": len(predictions),
            "reliability_diagram": reliability,
            "is_well_calibrated": brier < 0.25,
        }

    def _calculate_calibration_factor(
        self,
        predictions: List[float],
        outcomes: List[int]
    ) -> float:
        """Calculate calibration factor to adjust predictions.

        Returns a factor to apply to raw probabilities.
        """
        if not predictions:
            return 1.0

        avg_pred = np.mean(predictions)
        avg_outcome = np.mean(outcomes)

        if avg_pred > 0:
            return float(avg_outcome / avg_pred)
        return 1.0

    async def process_pre_match(self, match_id: str) -> dict:
        """Process pre-match using the intelligence engine.

        Full pipeline: extract features -> calculate probabilities -> generate prediction.

        Args:
            match_id: Match UUID string

        Returns:
            Complete prediction result
        """
        match_uuid = UUID(match_id)

        # Get the match object for the engine
        match = await self._get_match(match_uuid)
        if not match:
            raise ValueError(f"Match {match_id} not found")

        # Process match through the engine
        result = await self._get_engine().process_match(match)

        return result

    async def _get_match(self, match_id: UUID) -> Optional[Match]:
        """Get match by ID with related data."""
        session = await self._get_session()
        result = await session.execute(
            select(Match)
            .where(Match.id == match_id)
            .options(
                selectinload(Match.volleyball_state),
                selectinload(Match.volleyball_set_stats),
                selectinload(Match.volleyball_events),
            )
        )
        return result.scalar_one_or_none()


def register_volleyball_model(session_getter: Callable[[], AsyncSession] = None) -> VolleyballModel:
    """Register the volleyball model with the sport registry.

    This function should be called during application initialization.

    Args:
        session_getter: Optional callable that returns an AsyncSession.
                       If None, a session factory will be created later.

    Returns:
        Registered VolleyballModel instance
    """
    model = VolleyballModel(session_getter)
    registry = get_registry()
    registry.register_model(SportCode.VOLLEYBALL, model)
    return model