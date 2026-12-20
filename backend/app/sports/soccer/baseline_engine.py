"""Soccer-specific baseline model using logistic regression.

This module provides the SoccerBaselineModel class implementing
predict_pre_match, predict_live, and calibrate methods using logistic
regression, following the patterns from volleyball and basketball baseline
engines.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.model_selection import train_test_split

from app.sports.soccer.features import SoccerMatchFeatures

logger = logging.getLogger(__name__)


class SoccerBaselineModel:
    """Soccer baseline model using logistic regression for match outcome prediction.

    Implements predict_pre_match, predict_live, and calibrate methods
    following the patterns established in volleyball and basketball baseline
    engines.
    """

    def __init__(
        self,
        feature_names: Optional[List[str]] = None,
        C: float = 1.0,
        solver: str = "lbfgs",
        max_iter: int = 1000,
    ):
        """Initialize the SoccerBaselineModel.

        Args:
            feature_names: List of feature names expected by the model.
                If None, uses default 35 features from SoccerMatchFeatures.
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
            multi_class="auto",
            random_state=42,
        )
        self.is_trained = False
        self.brier_score = None
        self.log_loss_score = None
        self._trained_X = None
        self._trained_y = None

    @staticmethod
    def _default_feature_names() -> List[str]:
        """Return the default list of 35 feature names.

        These correspond to the features in SoccerMatchFeatures.to_model_input()
        in the order they are produced.
        """
        return [
            # Team strength ratings (3)
            "home_strength_rating",
            "away_strength_rating",
            "strength_diff",

            # Home/away form (4)
            "home_form_last_5",
            "away_form_last_5",
            "home_unbeaten_run",
            "away_unbeaten_run",

            # Recent results (6)
            "home_recent_wins",
            "away_recent_wins",
            "home_recent_draws",
            "away_recent_draws",
            "home_recent_losses",
            "away_recent_losses",

            # Goal statistics (6)
            "home_goals_scored_last_5",
            "away_goals_scored_last_5",
            "home_goals_conceded_last_5",
            "away_goals_conceded_last_5",
            "home_goal_diff_last_5",
            "away_goal_diff_last_5",

            # Head-to-head (6)
            "h2h_home_wins",
            "h2h_away_wins",
            "h2h_draws",
            "h2h_total_goals_avg",
            "h2h_home_goals_avg",
            "h2h_away_goals_avg",

            # Over/under trends (4)
            "home_over_2_5_pct",
            "away_over_2_5_pct",
            "home_both_teams_to_score_pct",
            "away_both_teams_to_score_pct",

            # League position (3)
            "home_league_position",
            "away_league_position",
            "position_diff",

            # Motivation/context (2)
            "home_motivation_factor",
            "away_motivation_factor",

            # Match importance (1)
            "match_importance",
        ]

    def predict_pre_match(
        self, features: SoccerMatchFeatures
    ) -> Dict[str, float]:
        """Predict pre-match win/draw/loss probabilities for home and away teams.

        Args:
            features: SoccerMatchFeatures dataclass with all features populated.

        Returns:
            Dictionary with home_win_prob, draw_prob, away_win_prob, and
            model_implied_odds.
        """
        if not self.is_trained:
            logger.warning(
                "Model not trained, returning equal probabilities"
            )
            return {
                "home_win_prob": 0.3333,
                "draw_prob": 0.3333,
                "away_win_prob": 0.3333,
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
                "home_win_prob": 0.3333,
                "draw_prob": 0.3333,
                "away_win_prob": 0.3333,
                "model_implied_odds": 1.0,
            }

        # Prepare input for model
        X = np.array([model_input])

        # Predict probabilities
        proba = self.model.predict_proba(X)[0]

        # Assuming 3-class classification: [away_win, draw, home_win]
        # or check model classes_
        if hasattr(self.model, "classes_"):
            # Map classes to outcomes - handle various class orderings
            home_idx = None
            draw_idx = None
            away_idx = None
            for i, c in enumerate(self.model.classes_):
                c_lower = str(c).lower()
                if c_lower in ("home", "h", "2"):
                    home_idx = i
                elif c_lower in ("draw", "d", "1"):
                    draw_idx = i
                elif c_lower in ("away", "a", "0"):
                    away_idx = i

            # Fallback if indices not found
            if home_idx is None:
                home_idx = 2 if len(proba) > 2 else 0
            if draw_idx is None:
                draw_idx = 1 if len(proba) > 1 else 0
            if away_idx is None:
                away_idx = 0 if len(proba) > 0 else 0
        else:
            # Default: assume [away, draw, home]
            if len(proba) == 3:
                away_idx, draw_idx, home_idx = 0, 1, 2
            elif len(proba) == 2:
                # Binary - assume home win vs not home
                home_idx = 1
                away_idx = 0
                draw_idx = 0
            else:
                away_idx, draw_idx, home_idx = 0, 1, 2

        home_win_prob = float(proba[home_idx])
        draw_prob = float(proba[draw_idx])
        away_win_prob = float(proba[away_idx])

        # Calculate model implied odds
        if home_win_prob > 0 and away_win_prob > 0:
            model_implied_odds = away_win_prob / home_win_prob
        else:
            model_implied_odds = 1.0

        return {
            "home_win_prob": round(home_win_prob, 4),
            "draw_prob": round(draw_prob, 4),
            "away_win_prob": round(away_win_prob, 4),
            "model_implied_odds": round(model_implied_odds, 4),
        }

    def predict_live(
        self, features: SoccerMatchFeatures, set_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, float]:
        """Predict live win/draw/loss probabilities during a match.

        Adjusts pre-match probabilities based on current match context
        (score, time, red cards, etc.).

        Args:
            features: SoccerMatchFeatures dataclass with current match state.
            set_context: Optional dict with additional match-specific context.

        Returns:
            Dictionary with home_win_prob, draw_prob, away_win_prob, and
            model_implied_odds adjusted for live match state.
        """
        if not self.is_trained:
            logger.warning(
                "Model not trained, returning equal probabilities"
            )
            return {
                "home_win_prob": 0.3333,
                "draw_prob": 0.3333,
                "away_win_prob": 0.3333,
                "model_implied_odds": 1.0,
            }

        # Get base pre-match prediction
        base_pred = self.predict_pre_match(features)

        # Start with base probabilities
        home_win_prob = base_pred["home_win_prob"]
        draw_prob = base_pred["draw_prob"]
        away_win_prob = base_pred["away_win_prob"]

        if set_context:
            home_goals = set_context.get("home_goals", features.home_goals_scored)
            away_goals = set_context.get("away_goals", features.away_goals_scored)
            red_card_home = set_context.get("red_card_home", False)
            red_card_away = set_context.get("red_card_away", False)

            # Adjust based on current score
            goal_diff = home_goals - away_goals
            if goal_diff > 0:
                # Home leading
                set_boost = min(0.3, abs(goal_diff) * 0.15)
                home_win_prob = min(1.0, home_win_prob + set_boost)
                draw_prob = max(0.0, draw_prob - set_boost / 2)
                away_win_prob = max(0.0, away_win_prob - set_boost / 2)
            elif goal_diff < 0:
                # Away leading
                set_boost = min(0.3, abs(goal_diff) * 0.15)
                away_win_prob = min(1.0, away_win_prob + set_boost)
                draw_prob = max(0.0, draw_prob - set_boost / 2)
                home_win_prob = max(0.0, home_win_prob - set_boost / 2)

            # Red card impact
            if red_card_home:
                away_win_prob = min(1.0, away_win_prob + 0.15)
                home_win_prob = max(0.0, home_win_prob - 0.15)
            if red_card_away:
                home_win_prob = min(1.0, home_win_prob + 0.15)
                away_win_prob = max(0.0, away_win_prob - 0.15)

            # Normalize probabilities to ensure they sum to 1
            total = home_win_prob + draw_prob + away_win_prob
            if total > 0:
                home_win_prob /= total
                draw_prob /= total
                away_win_prob /= total

        return {
            "home_win_prob": round(home_win_prob, 4),
            "draw_prob": round(draw_prob, 4),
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
            y: Target vector.
            X_val: Feature matrix for validation (optional).
            y_val: Target vector for validation (optional).

        Returns:
            Dictionary with brier_score, log_loss, and calibration metrics.
        """
        # Split training data for calibration
        X_train, X_cal, y_train, y_cal = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Train on training split
        self.model.fit(X_train, y_train)
        self.is_trained = True

        # Calculate calibration metrics on calibration set
        proba = self.model.predict_proba(X_cal)
        # Handle binary vs multi-class for Brier score
        if proba.shape[1] == 3:
            # Multi-class - simplified Brier score
            y_cal_one_hot = np.zeros_like(proba)
            for i, val in enumerate(y_cal):
                class_idx = list(self.model.classes_).index(val)
                y_cal_one_hot[i, class_idx] = 1
            self.brier_score = np.mean(np.sum((proba - y_cal_one_hot)**2, axis=1))
        else:
            y_cal_proba = proba[:, 1]
            self.brier_score = brier_score_loss(y_cal, y_cal_proba)

        self.log_loss_score = log_loss(y_cal, proba)

        # If validation provided, evaluate there too
        if X_val is not None and y_val is not None:
            val_proba = self.model.predict_proba(X_val)
            if val_proba.shape[1] == 3:
                y_val_one_hot = np.zeros_like(val_proba)
                for i, val in enumerate(y_val):
                    class_idx = list(self.model.classes_).index(val)
                    y_val_one_hot[i, class_idx] = 1
                val_brier = np.mean(np.sum((val_proba - y_val_one_hot)**2, axis=1))
            else:
                val_brier = brier_score_loss(y_val, val_proba[:, 1])
            val_log_loss = log_loss(y_val, val_proba)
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
            "coef": self.model.coef_.tolist() if hasattr(self.model, "coef_") and self.model.coef_ is not None else None,
            "intercept": self.model.intercept_.tolist() if hasattr(self.model, "intercept_") and self.model.intercept_ is not None else None,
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


def register_soccer_baseline_model(
    name: str = "soccer_baseline",
    feature_names: Optional[List[str]] = None,
    **model_kwargs,
) -> SoccerBaselineModel:
    """Register and return a SoccerBaselineModel instance.

    Args:
        name: Name identifier for the registered model.
        feature_names: List of feature names for the model.
        **model_kwargs: Additional keyword arguments for
            SoccerBaselineModel initialization.

    Returns:
        Configured SoccerBaselineModel instance.
    """
    model = SoccerBaselineModel(
        feature_names=feature_names,
        **model_kwargs,
    )
    logger.info(f"Registered soccer baseline model: {name}")
    return model
