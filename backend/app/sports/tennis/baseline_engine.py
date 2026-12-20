"""Tennis-specific baseline model using logistic regression.

This module provides the TennisBaselineModel class implementing
predict_pre_match, predict_live, and calibrate methods using logistic
regression, following the patterns from volleyball and basketball baseline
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

from app.sports.tennis.features import TennisMatchFeatures

logger = logging.getLogger(__name__)


class TennisBaselineModel:
    """Tennis baseline model using logistic regression for match outcome prediction.

    Implements predict_pre_match, predict_live, and calibrate methods
    following the patterns established in volleyball and basketball
    baseline engines.
    """

    def __init__(
        self,
        feature_names: Optional[List[str]] = None,
        C: float = 1.0,
        solver: str = "lbfgs",
        max_iter: int = 1000,
    ):
        """Initialize the TennisBaselineModel.

        Args:
            feature_names: List of feature names expected by the model.
                If None, uses default 35 features from TennisMatchFeatures.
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
        """Return the default list of 35 feature names.

        These correspond to the features in TennisMatchFeatures.to_model_input()
        in the order they are produced.
        """
        return [
            # Surface type (1 scalar feature)
            "surface_value",

            # Ranking: home, away, diff (3 features)
            "home_ranking",
            "away_ranking",
            "ranking_diff",

            # Head-to-head (8 features)
            "h2h_matches_played",
            "h2h_home_wins",
            "h2h_away_wins",
            "h2h_sets_home",
            "h2h_sets_away",
            "h2h_last_5_home_wins",
            "h2h_last_5_away_wins",
            "sets_in_head2head",

            # Recent form win rates (2 features)
            "home_recent_win_rate",
            "away_recent_win_rate",

            # Serve stats (8 features: aces, double faults, first/ second serve pct/ppts for both)
            "home_aces_per_match",
            "away_aces_per_match",
            "home_double_faults_per_match",
            "away_double_faults_per_match",
            "home_first_serve_pct",
            "away_first_serve_pct",
            "home_first_serve_points_won",
            "away_first_serve_points_won",

            # Return points (2 features)
            "home_return_points_won",
            "away_return_points_won",

            # Break points (4 features: faced and converted by each player)
            "home_break_points_faced",
            "away_break_points_faced",
            "home_break_points_converted",
            "away_break_points_converted",

            # Match state (4 features: sets won, current set, games in set)
            "home_sets_won",
            "away_sets_won",
            "current_set",
            "games_in_set",

            # Momentum and pressure (3 features)
            "home_momentum_index",
            "away_momentum_index",
            "home_pressure_index",
        ]

    def predict_pre_match(
        self, features: TennisMatchFeatures
    ) -> Dict[str, float]:
        """Predict pre-match win probabilities for home and away players.

        Args:
            features: TennisMatchFeatures dataclass with all features populated.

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
                "model_implied_odds": 2.0,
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
                "model_implied_odds": 2.0,
            }

        # Prepare input for model
        X = np.array([model_input])

        # Predict probabilities
        proba = self.model.predict_proba(X)[0]

        # Assuming binary classification: [away_win, home_win] or [home_win, away_win]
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
        self, features: TennisMatchFeatures, set_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, float]:
        """Predict live win probabilities during a match.

        Adjusts pre-match probabilities based on current set context
        (current set, games in set, break point situations, etc.).

        Args:
            features: TennisMatchFeatures dataclass with current match state.
            set_context: Optional dict with additional set-specific context
                        including break point status, game score, etc.

        Returns:
            Dictionary with home_win_prob, away_win_prob, and
            model_implied_odds adjusted for live match state.
        """
        if not self.is_trained:
            logger.warning(
                "Model not trained, returning equal probabilities"
            )
            return {
                "home_win_prob": 0.5,
                "away_win_prob": 0.5,
                "model_implied_odds": 2.0,
            }

        # Get base pre-match prediction
        base_pred = self.predict_pre_match(features)

        # Adjust based on live match state
        home_win_prob = base_pred["home_win_prob"]
        away_win_prob = base_pred["away_win_prob"]

        if set_context:
            current_set = set_context.get("current_set", features.current_set)
            games_in_set = set_context.get("games_in_set", features.games_in_set)
            home_games_won = set_context.get(
                "home_games_won_in_set", features.home_games_won_in_set
            )
            away_games_won = set_context.get(
                "away_games_won_in_set", features.away_games_won_in_set
            )
            home_break_point = set_context.get(
                "home_break_point", False
            )
            away_break_point = set_context.get(
                "away_break_point", False
            )
            set_score = set_context.get("set_score", None)

            # Calculate live adjustment factors
            # Advantage: winning player in current set gets boost
            set_advantage = home_games_won - away_games_won

            # Break point impact
            bp_impact = 0.05  # 5% probability shift per break point
            if home_break_point and not away_break_point:
                home_win_prob = min(1.0, home_win_prob + bp_impact)
                away_win_prob = max(0.0, away_win_prob - bp_impact)
            elif away_break_point and not home_break_point:
                home_win_prob = max(0.0, home_win_prob - bp_impact)
                away_win_prob = min(1.0, away_win_prob + bp_impact)

            # Set score impact (higher set lead = larger probability shift)
            if set_score:
                home_sets, away_sets = set_score
                if home_sets > away_sets:
                    # Home won more sets already
                    set_lead = home_sets - away_sets
                    set_boost = set_advantage * 0.03 + set_lead * 0.10
                    home_win_prob = min(1.0, home_win_prob + set_boost)
                    away_win_prob = max(0.0, away_win_prob - set_boost)
                elif away_sets > home_sets:
                    set_lead = away_sets - home_sets
                    set_boost = set_lead * 0.10
                    home_win_prob = max(0.0, home_win_prob - set_boost)
                    away_win_prob = min(1.0, away_win_prob + set_boost)

            # Momentum from recent games
            momentum = set_context.get("momentum", 0.0)
            home_win_prob = min(1.0, max(0.0, home_win_prob + momentum * 0.1))
            away_win_prob = 1 - home_win_prob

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
                random_state=42,
            )
            self.model.coef_ = np.array(model_data["coef"])
            self.model.intercept_ = np.array(model_data["intercept"])
            if model_data.get("classes"):
                self.model.classes_ = np.array(model_data["classes"])

        logger.info(f"Model loaded from {path}")


def register_tennis_baseline_model(
    name: str = "tennis_baseline",
    feature_names: Optional[List[str]] = None,
    **model_kwargs,
) -> TennisBaselineModel:
    """Register and return a TennisBaselineModel instance.

    This function follows the registration pattern from volleyball and
    basketball baseline engines.

    Args:
        name: Name identifier for the registered model.
        feature_names: List of feature names for the model.
        **model_kwargs: Additional keyword arguments for
            TennisBaselineModel initialization.

    Returns:
        Configured TennisBaselineModel instance.
    """
    model = TennisBaselineModel(
        feature_names=feature_names,
        **model_kwargs,
    )
    logger.info(f"Registered tennis baseline model: {name}")
    return model