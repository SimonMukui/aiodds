"""Baseball-specific baseline model using logistic regression.

This module provides the BaseballBaselineModel class implementing
predict_pre_match, predict_live, and calibrate methods using logistic
regression, following the patterns established in other sports baseline
engines.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.model_selection import train_test_split

from app.sports.baseball.features import BaseballMatchFeatures

logger = logging.getLogger(__name__)


class BaseballBaselineModel:
    """Baseball baseline model using logistic regression for match outcome prediction.

    Implements predict_pre_match, predict_live, and calibrate methods
    following the patterns established in other sports baseline engines.
    """

    def __init__(
        self,
        feature_names: Optional[List[str]] = None,
        C: float = 1.0,
        solver: str = "lbfgs",
        max_iter: int = 1000,
    ):
        """Initialize the BaseballBaselineModel.

        Args:
            feature_names: List of feature names expected by the model.
                If None, uses default features for baseball.
            C: Inverse of regularization strength; smaller strength stronger
                than default.
            solver: Optimization algorithm to use (lbfgs, liblinear, sag, saga).
            max_iter: Maximum number of iterations for convergence.
        """
        self.feature_names = feature_names or self._default_feature_names()
        self.model = LogisticRegression(
            C=C,
            solver=solver,
            max_iter=max_iter,
            random_state=42,
        )
        self.is_trained = False
        self.brier_score = None
        self.log_loss_score = None
        self._trained_X = None
        self._trained_y = None

    @staticmethod
    def _default_feature_names() -> List[str]:
        """Return the default list of baseball feature names.

        These correspond to the features in BaseballMatchFeatures.to_model_input()
        in the order they are produced.
        """
        return [
            # Team strength ratings
            "home_team_rating",
            "away_team_rating",
            "rating_diff",

            # Team offensive stats (season averages)
            "home_offensive_rating",
            "away_offensive_rating",
            "offensive_rating_diff",

            # Team pitching stats (season averages)
            "home_pitcher_era",
            "away_pitcher_era",
            "era_diff",

            # Bullpen stats
            "home_bullpen_era",
            "away_bullpen_era",

            # Recent form
            "home_recent_win_rate",
            "away_recent_win_rate",
            "home_recent_on_base_pct",
            "away_recent_on_base_pct",

            # Recent slugging
            "home_recent_slugging_pct",
            "away_recent_slugging_pct",

            # Home/away batting stats
            "home_batting_avg",
            "away_batting_avg",
            "home_on_base_pct",
            "away_on_base_pct",
            "home_slugging_pct",
            "away_slugging_pct",

            # Park factors
            "home_park_factor",
            "away_park_factor",

            # Weather conditions
            "home_wind_speed",
            "away_wind_speed",
            "humidity",

            # Rest days
            "home_days_rest",
            "away_days_rest",

            # Injury status
            "home_key_injured",
            "away_key_injured",

            # Umpire factors
            "umpire_strike_zone_width",
            "umpire_strike_zone_height",

            # Game context
            "game_importance",
            "day_night",

            # Inning and game state
            "current_inning",
            "home_runs",
            "away_runs",
            "home_hits",
            "away_hits",
            "home_errors",
            "away_errors",
            "outs",
            "home_on_first",
            "away_on_first",
            "home_on_second",
            "away_on_second",
            "home_on_third",
            "away_on_third",
            "rest_days_diff",
        ]

    def predict_pre_match(
        self, features: BaseballMatchFeatures
    ) -> Dict[str, float]:
        """Predict pre-match win probabilities for home and away teams.

        Args:
            features: BaseballMatchFeatures dataclass with all features populated.

        Returns:
            Dictionary with home_win_prob, away_win_prob, and
            model_implied_odds.
        """
        if not self.is_trained:
            logger.warning(
                "Model not trained, returning equal probabilities"
            )
            return {
                "home_win_prob": 0.5,
                "away_win_prob": 0.5,
                "model_implied_odds": 1.0,
            }

        model_input = features.to_model_input()

        # Ensure correct number of features
        if len(model_input) != len(self.feature_names):
            logger.error(
                f"Feature count mismatch: got {len(model_input)}, "
                f"expected {len(self.feature_names)}"
            )
            return {
                "home_win_prob": 0.5,
                "away_win_prob": 0.5,
                "model_implied_odds": 1.0,
            }

        # Prepare input for model
        X = np.array([model_input])

        # Predict probabilities
        proba = self.model.predict_proba(X)[0]

        # Assuming binary classification: [away_win, home_win] order by convention
        # Check model classes_
        if hasattr(self.model, "classes_"):
            # Find index of "home" class
            if 1 in self.model.classes_:
                home_idx = list(self.model.classes_).index(1)
            elif "home" in [str(c).lower() for c in self.model.classes_]:
                home_idx = next(
                    i for i, c in enumerate(self.model.classes_)
                    if str(c).lower() == "home"
                )
            else:
                home_idx = 0  # fallback
        else:
            home_idx = 0

        home_win_prob = float(proba[home_idx])
        away_win_prob = float(1 - home_win_prob)

        # Calculate model implied odds
        if home_win_prob > 0 and away_win_prob > 0:
            model_implied_odds = away_win_prob / home_win_prob
        else:
            model_implied_odds = 1.0

        return {
            "home_win_prob": round(home_win_prob, 4),
            "away_win_prob": round(away_win_prob, 4),
            "model_implied_odds": round(model_implied_odds, 4),
        }

    def predict_live(
        self, features: BaseballMatchFeatures, inning_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, float]:
        """Predict live win probabilities during a game.

        Adjusts pre-match probabilities based on current game context
        (inning, score, runners on base, outs, etc.).

        Args:
            features: BaseballMatchFeatures dataclass with current game state.
            inning_context: Optional dict with additional inning-specific context
                          including current inning, outs, runners on base,
                          score differential, etc.

        Returns:
            Dictionary with home_win_prob, away_win_prob, and
            model_implied_odds adjusted for live game state.
        """
        if not self.is_trained:
            logger.warning(
                "Model not trained, returning equal probabilities"
            )
            return {
                "home_win_prob": 0.5,
                "away_win_prob": 0.5,
                "model_implied_odds": 1.0,
            }

        # Get base pre-match prediction
        base_pred = self.predict_pre_match(features)

        home_win_prob = base_pred["home_win_prob"]
        away_win_prob = base_pred["away_win_prob"]

        if inning_context:
            current_inning = inning_context.get("current_inning", features.current_inning if hasattr(features, 'current_inning') else 1)
            outs = inning_context.get("outs", 0)
            home_runs = inning_context.get("home_runs", features.home_runs if hasattr(features, 'home_runs') else 0)
            away_runs = inning_context.get("away_runs", features.away_runs if hasattr(features, 'away_runs') else 0)
            home_hits = inning_context.get("home_hits", features.home_hits if hasattr(features, 'home_hits') else 0)
            away_hits = inning_context.get("away_hits", features.away_hits if hasattr(features, 'away_hits') else 0)
            home_errors = inning_context.get("home_errors", features.home_errors if hasattr(features, 'home_errors') else 0)
            away_errors = inning_context.get("away_errors", features.away_errors if hasattr(features, 'away_errors') else 0)
            home_on_first = inning_context.get("home_on_first", False)
            away_on_first = inning_context.get("away_on_first", False)
            home_on_second = inning_context.get("home_on_second", False)
            away_on_second = inning_context.get("away_on_second", False)
            home_on_third = inning_context.get("home_on_third", False)
            away_on_third = inning_context.get("away_on_third", False)
            score_differential = inning_context.get("score_differential", home_runs - away_runs)
            is_top_of_inning = inning_context.get("is_top_of_inning", True)

            # Calculate live adjustment factors

            # Score differential impact
            if score_differential > 0:
                # Home team leading
                lead_boost = min(0.15, abs(score_differential) * 0.03)
                home_win_prob = min(1.0, home_win_prob + lead_boost)
                away_win_prob = max(0.0, away_win_prob - lead_boost)
            elif score_differential < 0:
                # Away team leading
                lead_boost = min(0.15, abs(score_differential) * 0.03)
                home_win_prob = max(0.0, home_win_prob - lead_boost)
                away_win_prob = min(1.0, away_win_prob + lead_boost)

            # Inning impact (later innings favor the leading team more)
            inning_weight = abs(current_inning - 9) / 8.0  # 1st inning weight=0.875, 9th inning weight=0
            inning_boost = inning_weight * 0.10
            if score_differential > 0:
                home_win_prob = min(1.0, home_win_prob + inning_boost)
                away_win_prob = max(0.0, away_win_prob - inning_boost)
            elif score_differential < 0:
                home_win_prob = max(0.0, home_win_prob - inning_boost)
                away_win_prob = min(1.0, away_win_prob + inning_boost)

            # Outs impact (more outs favors the team batting, but context matters)
            outs_impact = outs * 0.02
            if is_top_of_inning:
                # Top of inning: visiting team has advantage with outs
                away_win_prob = min(1.0, away_win_prob + outs_impact)
                home_win_prob = max(0.0, home_win_prob - outs_impact)
            else:
                # Bottom of inning: home team has advantage with outs
                home_win_prob = min(1.0, home_win_prob + outs_impact)
                away_win_prob = max(0.0, away_win_prob - outs_impact)

            # Hits impact
            total_hits = home_hits + away_hits
            if total_hits > 0:
                hit_impact = 0.02 * total_hits
                if score_differential > 0:
                    home_win_prob = min(1.0, home_win_prob + hit_impact)
                    away_win_prob = max(0.0, away_win_prob - hit_impact)
                elif score_differential < 0:
                    home_win_prob = max(0.0, home_win_prob - hit_impact)
                    away_win_prob = min(1.0, away_win_prob + hit_impact)

            # Errors impact
            total_errors = home_errors + away_errors
            if total_errors > 0:
                error_impact = 0.03 * total_errors
                if score_differential > 0:
                    home_win_prob = min(1.0, home_win_prob + error_impact)
                    away_win_prob = max(0.0, away_win_prob - error_impact)
                elif score_differential < 0:
                    home_win_prob = max(0.0, home_win_prob - error_impact)
                    away_win_prob = min(1.0, away_win_prob + error_impact)

            # On-base situation impact
            runners_on = sum([int(home_on_first), int(home_on_second), int(home_on_third),
                            int(away_on_first), int(away_on_second), int(away_on_third)])
            if runners_on > 0:
                rbi_impact = 0.01 * runners_on
                if score_differential > 0:
                    home_win_prob = min(1.0, home_win_prob + rbi_impact)
                    away_win_prob = max(0.0, away_win_prob - rbi_impact)
                elif score_differential < 0:
                    home_win_prob = max(0.0, home_win_prob - rbi_impact)
                    away_win_prob = min(1.0, away_win_prob + rbi_impact)

        return {
            "home_win_prob": round(home_win_prob, 4),
            "away_win_prob": round(away_win_prob, 4),
            "model_implied_odds": round(away_win_prob / home_win_prob if home_win_prob > 0 else 1.0, 4),
        }

    def calibrate(
        self, X: np.ndarray, y: np.ndarray, X_val: Optional[np.ndarray] = None, y_val: Optional[np.ndarray] = None
    ) -> Dict[str, float]:
        """Calibrate the model using validation data.

        Uses Brier score and log loss to assess and improve
        probability calibration.

        Args:
            X: Feature matrix for training.
            y: Target vector (1 for home win, 0 for away win).
            X_val: Feature matrix for validation (optional).
            y_val: Target vector for validation (optional).

        Returns:
            Dictionary with brier_score, log_loss, and calibration error.
        """
        # Split training data for calibration
        X_train, X_cal, y_train, y_cal = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Train on training split
        self.model.fit(X_train, y_train)
        self.is_trained = True

        # Calculate calibration metrics on calibration set
        y_cal_proba = self.model.predict_proba(X_cal)[:, 1]
        self.brier_score = brier_score_loss(y_cal, y_cal_proba)
        self.log_loss_score = log_loss(y_cal, y_cal_proba)

        # If validation provided, evaluate there too
        if X_val is not None and y_val is not None:
            y_val_proba = self.model.predict_proba(X_val)[:, 1]
            val_brier = brier_score_loss(y_val, y_val_proba)
            val_log_loss = log_loss(y_val, y_val_proba)
        else:
            val_brier = self.brier_score
            val_log_loss = self.log_loss_score

        # Store training data for reference
        self._trained_X = X
        self._trained_y = y

        return {
            "brier_score": round(self.brier_score, 4),
            "log_loss": round(self.log_loss_score, 4),
            "val_brier_score": round(val_brier, 4),
            "val_log_loss": round(val_log_loss, 4),
        }

    def save_model(self, path: str) -> None:
        """Save the trained model to disk.

        Args:
            path: File path to save the model (JSON format).
        """
        model_data = {
            "feature_names": self.feature_names,
            "coef": self.model.coef_.tolist() if self.model.coef_ is not None else None,
            "intercept": self.model.intercept_.tolist() if self.model.intercept_ is not None else None,
            "classes": self.model.classes_.tolist() if hasattr(self.model, "classes_") else None,
            "is_trained": self.is_trained,
            "brier_score": self.brier_score,
            "log_loss_score": self.log_loss_score,
        }

        import os
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

        with open(path, "w") as f:
            json.dump(model_data, f, indent=2)

        logger.info(f"Model saved to {path}")

    def load_model(self, path: str) -> None:
        """Load a trained model from disk.

        Args:
            path: File path to load the model from (JSON format).
        """
        import os
        import json

        if not os.path.exists(path):
            raise FileNotFoundError(f"Model file not found: {path}")

        with open(path, "r") as f:
            model_data = json.load(f)

        self.feature_names = model_data.get("feature_names", self._default_feature_names())
        self.is_trained = model_data.get("is_trained", False)
        self.brier_score = model_data.get("brier_score")
        self.log_loss_score = model_data.get("log_loss_score")

        if self.is_trained and model_data.get("coef") is not None:
            self.model = LogisticRegression(
                C=1.0,
                solver="lbfgs",
                max_iter=1000,
                multi_class="auto",
                random_state=42,
            )
            self.model.coef_ = np.array(model_data["coef"])
            self.model.intercept_ = np.array(model_data["intercept"])
            if model_data.get("classes"):
                self.model.classes_ = np.array(model_data["classes"])

        logger.info(f"Model loaded from {path}")


def register_baseball_baseline_model(
    name: str = "baseball_baseline",
    feature_names: Optional[List[str]] = None,
    **model_kwargs,
) -> BaseballBaselineModel:
    """Register and return a BaseballBaselineModel instance.

    This function follows the registration pattern from other sports
    baseline engines.

    Args:
        name: Name identifier for the registered model.
        feature_names: List of feature names for the model.
        **model_kwargs: Additional keyword arguments for
            BaseballBaselineModel initialization.

    Returns:
        Configured BaseballBaselineModel instance.
    """
    model = BaseballBaselineModel(
        feature_names=feature_names,
        **model_kwargs,
    )
    logger.info(f"Registered baseball baseline model: {name}")
    return model