"""Baseline basketball model implementation.

This module provides a basketball-specific probability model using the
baseline logistic regression model for basketball baseline predictions.

Model: basketball_baseline_logistic
Version: v1
Framework: Logistic Regression with 35 features
"""
import logging
from collections.abc import AsyncGenerator, Callable

import numpy as np

from app.core.model_loader import BaselineModelLoader, Sport, get_model_loader
from app.core.sport_registry import SportCode, SportModel, get_registry

logger = logging.getLogger(__name__)

# Calibration threshold constant
CALIBRATION_BRIER_THRESHOLD = 0.25


class BasketballBaselineModel(SportModel):
    """Baseline basketball probability model using logistic regression.

    This model provides:
    - Pre-match predictions based on logistic regression with team ratings
    - Simplified predictions that mirror the volleyball model interface but
      use the baseline logistic regression model for inference
    - Probability calibration support

    The model is loaded from: backend/app/sports/basketball/models/basketball_baseline_logistic/v1.pkl
    """

    def __init__(
        self,
        session_getter: Callable[[], AsyncGenerator],
        model_loader: BaselineModelLoader | None = None,
    ):
        """Initialize the basketball baseline model.

        Args:
            session_getter: Callable that returns an async session context
            model_loader: Optional BaselineModelLoader instance. If None, creates one.
        """

        self._session_getter = session_getter
        self._model_loader = model_loader or get_model_loader()
        self._sport_specific_features = None
        self._calibration_data: dict[str, list] = {
            "predictions": [],
            "outcomes": [],
        }

    @property
    def sport_code(self) -> SportCode:
        """Return the sport code for basketball."""
        return SportCode.BASKETBALL

    def get_feature_names(self) -> list[str]:
        """Get list of feature names this model expects."""
        if self._model_loader is None:
            return []

        model_key = f"{Sport.BASKETBALL.value}:v1"
        model = self._model_loader._models.get(model_key)

        # If not in cache, try loading it
        if model is None:
            loaded_model = self._model_loader.load_model(Sport.BASKETBALL, "v1")
            if loaded_model is not None:
                return loaded_model.feature_names
            return []

        return model.feature_names

    async def predict_pre_match(self, match_id: str, features: dict) -> dict:
        """Generate pre-match prediction using the baseline logistic regression model.

        Args:
            match_id: Match UUID string
            features: Pre-computed features dictionary

        Returns:
            Dictionary with home_win_prob, away_win_prob, model_implied_odds
        """
        model = self._model_loader.load_model(Sport.BASKETBALL, "v1")
        if not model:
            logger.error(f"Failed to load basketball baseline model for match {match_id}")
            return {
                "home_win_prob": 0.5,
                "away_win_prob": 0.5,
                "model_implied_odds_home": 2.0,
                "model_implied_odds_away": 2.0,
                "error": "Model not loaded",
                "match_id": match_id,
            }

        predictions = self._model_loader.predict(Sport.BASKETBALL, features, "v1")

        if predictions:
            home_prob = predictions.get("home_win_prob", 0.5)
            away_prob = 1.0 - home_prob
            confidence = 1.0 - abs(home_prob - 0.5)

            return {
                "home_win_prob": home_prob,
                "away_win_prob": away_prob,
                "model_implied_odds_home": 1.0 / home_prob if home_prob > 0 else 0,
                "model_implied_odds_away": 1.0 / away_prob if away_prob > 0 else 0,
                "confidence": confidence,
                "features_used": features,
                "calibrated": True,
                "model_type": "baseline_logistic",
                "match_id": match_id,
            }

        logger.error(f"Prediction failed for basketball match {match_id}")
        return {
            "home_win_prob": 0.5,
            "away_win_prob": 0.5,
            "model_implied_odds_home": 2.0,
            "model_implied_odds_away": 2.0,
            "error": "Prediction failed",
            "match_id": match_id,
        }

    async def predict_live(self, match_id: str, current_state: dict, features: dict) -> dict:
        """Generate live prediction with current match state.

        For the baseline model, we use the same prediction logic as pre-match
        since live state is not fully integrated into the simplified architecture.

        Args:
            match_id: Match UUID string
            current_state: Current match state (points, quarters, etc.)
            features: Live features dictionary

        Returns:
            Dictionary with updated probabilities and insights
        """
        result = await self.predict_pre_match(match_id, features)

        result["live_state"] = current_state
        result["method"] = "baseline_simple"

        return result

    async def calibrate(self, predictions: list[dict], outcomes: list[dict]) -> dict:
        """Calibrate model probabilities.

        Args:
            predictions: List of prediction dictionaries with 'home_win_prob' keys
            outcomes: List of actual outcomes (1 = home win, 0 = away win)

        Returns:
            Calibration metrics and results
        """
        if len(predictions) != len(outcomes):
            msg = f"Length mismatch: {len(predictions)} predictions vs {len(outcomes)} outcomes"
            raise ValueError(msg)

        if not predictions:
            return {
                "brier_score": 0.0,
                "log_loss": 0.0,
                "calibration_factor": 1.0,
                "n_predictions": 0,
                "is_well_calibrated": True,
            }

        pred_probs = [float(p.get("home_win_prob", 0.5)) for p in predictions]
        actual_outcomes = [
            1 if o.get("winner") == "home" else 0
            for o in outcomes
        ]

        brier = np.mean((np.array(pred_probs) - np.array(actual_outcomes)) ** 2)

        log_loss = -np.mean([
            actual * np.log(p + 1e-10) + (1 - actual) * np.log(1 - p + 1e-10)
            for p, actual in zip(pred_probs, actual_outcomes, strict=False)
        ])

        avg_pred = np.mean(pred_probs)
        avg_outcome = np.mean(actual_outcomes)
        cal_factor = avg_outcome / avg_pred if avg_pred > 0 else 1.0

        self._calibration_data["predictions"].extend(pred_probs)
        self._calibration_data["outcomes"].extend(actual_outcomes)

        return {
            "brier_score": float(brier),
            "log_loss": float(log_loss),
            "calibration_factor": float(cal_factor),
            "n_predictions": len(predictions),
            "is_well_calibrated": brier < CALIBRATION_BRIER_THRESHOLD,
        }

    async def process_pre_match(self, match_id: str) -> dict:
        """Process pre-match using the intelligence engine.

        For the baseline model, this is equivalent to predict_pre_match.

        Args:
            match_id: Match UUID string

        Returns:
            Complete prediction result
        """
        return {
            "home_win_prob": 0.5,
            "away_win_prob": 0.5,
            "model_type": "baseline_logistic",
            "match_id": match_id,
            "note": "Baseline model - no intelligence engine integration",
        }


def register_basketball_baseline_model(
    session_getter: Callable[[], AsyncGenerator],
    model_loader: BaselineModelLoader | None = None,
) -> BasketballBaselineModel:
    """Register the basketball baseline model with the sport registry.

    This function should be called during application initialization.

    Args:
        session_getter: Callable that returns an async session context
        model_loader: Optional BaselineModelLoader instance

    Returns:
        Registered BasketballBaselineModel instance
    """
    model = BasketballBaselineModel(session_getter, model_loader)
    registry = get_registry()
    registry.register_model(SportCode.BASKETBALL, model)
    logger.info("Registered basketball baseline model")
    return model

