"""Model Loading Infrastructure for AIOdds Baseline Models.

This module provides infrastructure for loading and serving the baseline
logistic regression models for basketball, cricket, and volleyball that were
trained as part of Stage 7.4: Model Serving Infrastructure.

Architecture:
- BaselineModelLoader: Loads pickle models from the artifacts directory
- BaselineModel: Wrapper class for logistic regression inference
- SportModelRegistry: Registry for model availability and capabilities

All baseline models are pre-trained using the mock-provider dataset and stored
as pickle files in backend/app/sports/*/models/*_baseline_logistic/{version}.pkl
"""
import logging
import pickle
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


class MockModel:
    """Mock model class for deserialization of pre-trained models.

    This class is used when loading pickle files that contain mock-trained
    models. It mimics the sklearn LogisticRegression API.
    """

    def __init__(self, sport: str = "unknown", model_id: str | None = None,
                 version: str = "v1", coef: Any = None,
                 intercept: Any = None, feature_count: int = 35):
        """Initialize the mock model."""
        self.sport = sport
        self.model_id = model_id or f"{sport}_baseline_logistic"
        self.version = version
        self.coef_ = coef if coef is not None else np.zeros((feature_count, 1))
        self.intercept_ = intercept if intercept is not None else np.array([0.0])
        self._feature_count = feature_count
        self.feature_names = self._generate_feature_names()

    def _generate_feature_names(self) -> list[str]:
        """Generate sensible feature names for the sport."""
        if "basketball" in self.sport:
            base = ["rating_diff", "home_advantage", "home_offensive_rating",
                    "away_offensive_rating", "home_defensive_rating", "away_defensive_rating",
                    "home_pace", "away_pace", "home_eFG_pct", "away_eFG_pct",
                    "home_TOV_pct", "away_TOV_pct", "home_ORB_pct", "away_ORB_pct",
                    "home_FTr", "away_FTr", "home_ast_pct", "away_ast_pct",
                    "home_Stl_pct", "away_Stl_pct", "home_Blk_pct", "away_Blk_pct",
                    "home_USG_pct", "away_USG_pct", "home_ORTG", "away_ORTG",
                    "home_DRtg", "away_DRty", "home_rest_days", "away_rest_days",
                    "home_back_to_back", "away_back_to_back", "home_clutch", "away_clutch",
                    "competition_level"]
        elif "cricket" in self.sport:
            base = ["rating_diff", "run_rate_diff", "required_run_rate", "current_run_rate",
                    "overs_remaining", "wickets_lost", "runs_required", "target_score",
                    "batting_rating_diff", "bowling_rating_diff", "home_advantage",
                    "home_batting_strength", "away_batting_strength", "home_bowling_strength",
                    "away_bowling_strength", "home_form", "away_form", "h2h_home",
                    "is_chasing", "is_4th_innings", "home_field", "pitch_favor_home",
                    "weather_impact", "home_powerplay", "away_powerplay", "home_death",
                    "away_death", "home_finish", "away_finish", "home_stadium",
                    "away_stadium", "home_fan_attendance", "away_fan_attendance",
                    "competition_level", "home_momentum", "away_momentum"]
        elif "soccer" in self.sport:
            base = [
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
                "home_motivation_factor",
                "away_motivation_factor",
                # Match importance (1)
                "match_importance",
            ]
        elif "baseball" in self.sport:
            base = [
                # Team strength ratings (3)
                "home_team_rating",
                "away_team_rating",
                "rating_diff",
                # Offensive ratings (3)
                "home_offensive_rating",
                "away_offensive_rating",
                "offensive_rating_diff",
                # Pitching ERA stats (3)
                "home_pitcher_era",
                "away_pitcher_era",
                "era_diff",
                # Bullpen ERA (2)
                "home_bullpen_era",
                "away_bullpen_era",
                # Recent form (4)
                "home_recent_win_rate",
                "away_recent_win_rate",
                "home_recent_on_base_pct",
                "away_recent_on_base_pct",
                # Recent slugging (2)
                "home_recent_slugging_pct",
                "away_recent_slugging_pct",
                # Home/away batting stats (6)
                "home_batting_avg",
                "away_batting_avg",
                "home_on_base_pct",
                "away_on_base_pct",
                "home_slugging_pct",
                "away_slugging_pct",
                # Park factors (2)
                "home_park_factor",
                "away_park_factor",
                # Weather conditions (3)
                "home_wind_speed",
                "away_wind_speed",
                "humidity",
                # Rest days (2)
                "home_days_rest",
                "away_days_rest",
                # Injury status (2)
                "home_key_injured",
                "away_key_injured",
                # Umpire factors (2)
                "umpire_strike_zone_width",
                "umpire_strike_zone_height",
                "umpire_experience",
                # Game context (2)
                "game_importance",
                "day_night",
                # Inning and game state (10)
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
            ]
        else:  # volleyball
            base = [
                # Match context (ordered to match to_model_input())
                "current_set", "sets_to_win", "max_sets", "home_sets_won", "away_sets_won",
                "sets_remaining", "home_points", "away_points", "point_diff", "home_team_serving",
                "serve_streak", "set_progress", "time_elapsed_minutes",
                # Rating features
                "home_team_rating_overall", "away_team_rating_overall", "rating_diff_overall",
                "home_attack_rating", "away_attack_rating",
                "home_serve_rating", "away_serve_rating",
                "home_block_rating", "away_block_rating",
                "home_reception_rating", "away_reception_rating",
                "home_defense_rating", "away_defense_rating",
                "form_diff", "home_first_set_rating", "away_first_set_rating",
                "home_deciding_set_rating", "away_deciding_set_rating", "home_court_advantage",
                # Pressure and set points
                "is_set_point", "is_match_point", "is_deciding_set",
                "points_to_set_win_home", "points_to_set_win_away", "pressure_index",
                # Rotation advantages
                "home_rotation_advantage", "away_rotation_advantage",
                # Momentum indicators
                "momentum_3_rally", "momentum_5_rally", "momentum_10_rally",
                # Efficiency metrics
                "home_attack_efficiency", "away_attack_efficiency",
                "home_serve_efficiency", "away_serve_efficiency",
                "home_reception_quality", "away_reception_quality",
                "home_block_rate", "away_block_rate",
                # Serve percentage metrics
                "home_serve_pct", "away_serve_pct",
                # Data quality
                "events_analyzed", "data_completeness", "competition_level",
            ]

        return base[:self._feature_count]

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict probabilities using logistic regression formula.

        Args:
            X: Input features as numpy array

        Returns:
            Probability array with shape (n_samples, 2) where column 1 is P(home win)
        """
        x = np.asarray(X)
        if x.ndim == 1:
            x = x.reshape(1, -1)

        # Ensure coef_ is proper 2D array
        coef = np.asarray(self.coef_)
        if coef.ndim == 3:  # Shape like [[c1], [c2], ...]
            coef = coef.squeeze(axis=-1)
        if coef.ndim == 2 and coef.shape[1] == 1:
            coef = coef.T  # Transpose to (1, n_features) for dot product
            coef = coef.T  # Get back to (n_features, 1)

        # Ensure proper shape
        if coef.shape != (len(self.feature_names), 1) and coef.shape != (len(self.feature_names),):
            coef = np.asarray(self.coef_).reshape(len(self.feature_names), 1)

        intercept = np.asarray(self.intercept_).flatten()[0]

        # Compute linear combination: X @ coef + intercept
        linear = np.dot(X, coef.flatten()) + intercept

        # Apply sigmoid for probability of positive class
        try:
            proba = 1 / (1 + np.exp(-linear))
        except (OverflowError, FloatingPointError):
            proba = np.where(linear >= 0, 1.0, 0.0)

        # Return probabilities for both classes: [P(away), P(home)]
        return np.column_stack([1 - proba, proba])

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict class labels."""
        proba = self.predict_proba(X)
        return (proba[:, 1] >= 0.5).astype(int)

    @property
    def feature_count(self) -> int:
        """Get the number of features."""
        return getattr(self, "_feature_count", len(self.feature_names) if self.feature_names else 0)

    def __setstate__(self, state):
        """Restore state after unpickling - regenerate feature_names from sport."""
        self.__dict__.update(state)
        # Ensure feature_names is generated based on sport
        if not hasattr(self, "feature_names") or not self.feature_names:
            self._feature_count = getattr(self, "_feature_count",
                                          len(getattr(self, "coef_", [])))
            self.feature_names = self._generate_feature_names()
        # Ensure coef_ and intercept_ are proper numpy arrays
        if isinstance(self.coef_, list):
            self.coef_ = np.asarray(self.coef_)
        if isinstance(self.intercept_, (list, float)):
            self.intercept_ = np.asarray(self.intercept_)


# Register MockModel in __main__ module namespace for pickle deserialization
# Pickle files were saved with 'main' module, so we need to register this class there
if "__main__" not in sys.modules:
    sys.modules["__main__"] = sys.modules[__name__]


class Sport(Enum):
    """Supported sports for baseline models."""
    BASKETBALL = "basketball"
    BASEBALL = "baseball"
    CRICKET = "cricket"
    VOLLEYBALL = "volleyball"
    SOCCER = "soccer"


class ModelType(Enum):
    """Model type enumeration."""
    BASELINE_LOGISTIC = "baseline_logistic"


@dataclass
class ModelSpecificFeatures:
    """Feature schema for a specific sport's baseline model."""
    feature_names: list[str] = field(default_factory=list)
    feature_importance: dict[str, float] = field(default_factory=dict)
    n_features: int = 0


@dataclass
class BaselineModelMetadata:
    """Metadata about a loaded baseline model."""
    sport: str
    model_type: str
    version: str
    feature_schema_version: str
    model_path: str
    is_loaded: bool = False
    feature_count: int = 0
    last_loaded_at: str | None = None
    feature_importance: dict[str, float] = field(default_factory=dict)
    license: str = "MIT"
    authors: str = "Claude Code"
    source: str = "https://github.com/aiodds/aiodds"


class BaselineModel:
    """Baseline logistic regression model wrapper.

    This class wraps a pre-trained logistic regression model and provides
    inference capabilities for a specific sport's baseline model.

    Usage:
    >>> loader = BaselineModelLoader()
    >>> loader.load_model(Sport.VOLLEYBALL, "v1")
    >>> prediction = loader.predict(Sport.VOLLEYBALL, features_dict)
    """

    def __init__(
        self,
        model: Any,
        feature_names: list[str],
        metadata: BaselineModelMetadata,
    ):
        """Initialize the baseline model.

        Args:
            model: Trained logistic regression model (scikit-learn compatible)
            feature_names: List of feature names in the correct order
            metadata: Model metadata
        """
        self._model = model
        self._feature_names = feature_names
        self._metadata = metadata
        self._metadata.is_loaded = True
        self._metadata.feature_count = len(feature_names)
        self._metadata.last_loaded_at = datetime.now(UTC).isoformat()

        logger.info(
            f"Loaded baseline {metadata.sport} {metadata.model_type} v{metadata.version} "
            f"with {len(feature_names)} features"
        )

    @property
    def model(self) -> Any:
        """Get the underlying model object."""
        return self._model

    @property
    def feature_names(self) -> list[str]:
        """Get the feature names."""
        return self._feature_names

    @property
    def metadata(self) -> BaselineModelMetadata:
        """Get the model metadata."""
        return self._metadata

    def predict_proba(self, features: dict[str, float]) -> dict[str, float]:
        """Make probability prediction for home win.

        Args:
            features: Dictionary of feature values (any missing features default to 0)

        Returns:
            Dictionary with home_win_prob and away_win_prob
        """
        # Ensure all features are present
        x = np.zeros(len(self._feature_names))
        for i, name in enumerate(self._feature_names):
            x[i] = features.get(name, 0.0)

        # Convert to 2D array for predict_proba
        x_2d = x.reshape(1, -1)

        # Get probabilities using the model's predict_proba
        try:
            proba = self._model.predict_proba(x_2d)[0]
            home_prob = float(proba[1])  # Probability of positive class (home win)
            away_prob = 1.0 - home_prob
        except Exception as e:
            logger.exception(f"Error predicting probability: {e}")
            # Fallback: use simple linear combination
            coef = np.asarray(self._model.coef_).flatten()
            intercept = float(np.asarray(self._model.intercept_).flatten()[0])
            linear = np.dot(x, coef) + intercept
            home_prob = 1.0 / (1.0 + np.exp(-linear))
            away_prob = 1.0 - home_prob

        return {
            "home_win_prob": home_prob,
            "away_win_prob": away_prob,
        }

    def predict(self, features: dict[str, float]) -> tuple[str, float]:
        """Make class prediction and probability.

        Args:
            features: Dictionary of feature values

        Returns:
            Tuple of (predicted_class, probability) where class is "home" or "away"
        """
        probs = self.predict_proba(features)
        predicted_class = "home" if probs["home_win_prob"] >= 0.5 else "away"
        return predicted_class, probs["home_win_prob"]

    def get_feature_importance(self) -> dict[str, float]:
        """Get feature importance if available.

        Returns:
            Dictionary mapping feature names to importance scores
        """
        return self._metadata.feature_importance


class BaselineModelLoader:
    """Loader for baseline logistic regression models.

    Manages loading, caching, and serving of baseline models for all sports.

    Model Locations:
    - backend/app/sports/basketball/models/basketball_baseline_logistic/v1.pkl
    - backend/app/sports/cricket/models/cricket_baseline_logistic/v1.pkl
    - backend/app/sports/volleyball/models/volleyball_baseline_logistic/v1.pkl

    Lifecycle:
    - Models are lazy-loaded on first request
    - Models are cached in memory after loading
    - Loading failures are cached to avoid repeated attempts
    """

    def __init__(self, project_root: Path | None = None):
        """Initialize the model loader.

        Args:
            project_root: Path to the project root. Defaults to auto-detected.
        """
        if project_root is None:
            # Auto-detect project root
            project_root = self._find_project_root()
        self._project_root = Path(project_root)
        self._models: dict[str, BaselineModel] = {}  # sport:version -> model
        self._loading_errors: dict[str, str] = {}  # sport:version -> error message

    @property
    def project_root(self) -> Path:
        """Get the project root directory."""
        return self._project_root

    def _find_project_root(self) -> Path:
        """Find the project root by looking for the app directory."""
        # Check common project root locations
        cwd = Path.cwd()

        # If we're in backend/ directory, project root is parent
        if cwd.name == "backend" and (cwd.parent / "frontend").exists():
            return cwd.parent

        # Check if we're in backend directory and project root is two levels up
        if cwd.name == "backend" and cwd.parent.name not in ("app", "tests"):
            # We might be in backend/app/... or backend/tests/...
            if (cwd.parent.parent / "frontend").exists():
                return cwd.parent.parent
            # Or we might be directly in the backend folder, project root is parent
            if (cwd / "app").exists():
                return cwd

        # Look for project markers
        current = cwd
        while current.parent != current:
            # Check for frontend directory (project marker)
            if (current / "frontend").exists() and (current / "backend").exists():
                return current
            # Check for specific files that indicate project root
            if (current / "CLAUDE.md").exists():
                return current
            current = current.parent

        # Default: if app/ directory exists in cwd, use it as project root
        if (cwd / "app").exists():
            return cwd

        # Fallback to parent of backend if we're in a nested structure
        return cwd

    def _get_model_path(self, sport: Sport, version: str = "v1") -> Path:
        """Get the file path for a model.

        Args:
            sport: Sport enum
            version: Model version string

        Returns:
            Path object to the model pickle file
        """
        model_subdir = f"{sport.value}_baseline_logistic"
        model_filename = f"{version}.pkl"

        # Define possible model paths in order of preference
        possible_paths = [
            # Location 1: artifacts/models/ at project root level (for basketball, cricket, volleyball)
            self._project_root / "artifacts" / "models" / model_subdir / model_filename,
            # Location 2: backend/app/sports/*/models/ (standard backend structure)
            self._project_root / "backend" / "app" / "sports" / sport.value / "models" / model_subdir / model_filename,
            # Location 3: app/sports/*/models/ (if running from project root)
            self._project_root / "app" / "sports" / sport.value / "models" / model_subdir / model_filename,
        ]

        # Return first existing path, or first path if none exist (will fail with clear error)
        for path in possible_paths:
            if path.exists():
                return path

        return possible_paths[0]  # Will fail at load time with clear error message

    @property
    def models(self) -> dict[str, BaselineModel]:
        """Get all loaded models."""
        return self._models

    def get_model_path(self, sport: Sport, version: str = "v1") -> Path:
        """Get the file path for a model.

        Args:
            sport: Sport enum
            version: Model version string

        Returns:
            Path object to the model pickle file
        """
        model_subdir = f"{sport.value}_baseline_logistic"
        model_filename = f"{version}.pkl"

        # Define possible model paths in order of preference
        possible_paths = [
            # Location 1: artifacts/models/ at project root level (for basketball, cricket, volleyball)
            self._project_root / "artifacts" / "models" / model_subdir / model_filename,
            # Location 2: backend/app/sports/*/models/ (standard backend structure)
            self._project_root / "backend" / "app" / "sports" / sport.value / "models" / model_subdir / model_filename,
            # Location 3: app/sports/*/models/ (if running from project root)
            self._project_root / "app" / "sports" / sport.value / "models" / model_subdir / model_filename,
        ]

        # Return first existing path, or first path if none exist (will fail with clear error)
        for path in possible_paths:
            if path.exists():
                return path

        return possible_paths[0]  # Will fail at load time with clear error message

    def load_model(
        self,
        sport: Sport,
        version: str = "v1",
        force_reload: bool = False,
    ) -> BaselineModel | None:
        """Load a baseline model.

        Args:
            sport: Sport enum
            version: Model version string
            force_reload: Force reload even if already loaded

        Returns:
            Loaded BaselineModel or None if loading failed
        """
        model_key = f"{sport.value}:{version}"

        # Return cached model if available and not forcing reload
        if model_key in self._models and not force_reload:
            logger.debug(f"Returning cached model for {model_key}")
            return self._models[model_key]

        # Return cached error if previously failed
        if model_key in self._loading_errors:
            logger.error(f"Skipping load for {model_key} due to previous error: {self._loading_errors[model_key]}")
            return None

        # Try to load the model
        try:
            model_path = self.get_model_path(sport, version)

            if not model_path.exists():
                error_msg = f"Model file not found: {model_path}"
                self._loading_errors[model_key] = error_msg
                logger.error(error_msg)
                return None

            logger.info(f"Loading model from {model_path}...")

            # Set up namespace for pickle deserialization
            # The pickle files contain MockModel objects that were pickled with __main__ namespace
            # We need to ensure MockModel is available in __main__ before unpickling
            if "__main__" not in sys.modules:
                sys.modules["__main__"] = sys.modules[__name__]
            # Ensure MockModel is accessible in __main__ for pickle deserialization
            sys.modules["__main__"].MockModel = MockModel  # type: ignore[attr-defined]

            # Load the pickle file
            with open(model_path, "rb") as f:
                model_data = pickle.load(f)

            # Extract model and feature names from pickle file
            # The pickle contains a MockModel object directly with feature_names attribute
            if isinstance(model_data, MockModel):
                model = model_data
                feature_names = model.feature_names
                sport_name = model.sport
                model_version = model.version
                feature_count = model.feature_count
            elif isinstance(model_data, dict):
                # Alternative format: dict with model and metadata
                model = model_data.get("model")  # type: ignore[assignment]
                feature_names = model_data.get("feature_names", [])
                metadata_data = model_data.get("metadata", {})
                sport_name = metadata_data.get("sport", sport.value)
                model_version = metadata_data.get("version", version)
                feature_count = len(feature_names) if feature_names else 0
                # model can be None here, check below
                if model is None:
                    error_msg = "Invalid model file: missing model object in dict"
                    self._loading_errors[model_key] = error_msg
                    logger.error(error_msg)
                    return None
            else:
                # Unknown format - try to extract what we can
                model = model_data
                feature_names = getattr(model, "feature_names", [])
                if not feature_names:
                    feature_names = getattr(model, "feature_names_in_", [])
                sport_name = getattr(model, "sport", sport.value)
                model_version = getattr(model, "version", version)
                feature_count = getattr(model, "feature_count", len(feature_names))

            if not model:
                error_msg = "Invalid model file: missing model object"
                self._loading_errors[model_key] = error_msg
                logger.error(error_msg)
                return None

            if not feature_names:
                error_msg = "Invalid model file: missing feature_names"
                self._loading_errors[model_key] = error_msg
                logger.error(error_msg)
                return None

            # Create metadata
            metadata = BaselineModelMetadata(
                sport=sport_name,
                model_type="baseline_logistic",
                version=model_version,
                feature_schema_version=f"{feature_count}-feature-{model_version}",
                model_path=str(model_path),
            )

            # Create and cache the model
            baseline_model = BaselineModel(model, feature_names, metadata)
            self._models[model_key] = baseline_model

            # Clear loading error cache
            self._loading_errors.pop(model_key, None)

            return baseline_model

        except Exception as e:
            error_msg = f"Failed to load model {model_key}: {str(e)}"
            self._loading_errors[model_key] = error_msg
            logger.error(error_msg, exc_info=True)
            return None

    def predict(
        self,
        sport: Sport,
        features: dict[str, float],
        version: str = "v1",
    ) -> dict[str, float] | None:
        """Make prediction for a sport.

        Args:
            sport: Sport enum
            features: Dictionary of feature values
            version: Model version string

        Returns:
            Dictionary with home_win_prob and away_win_prob, or None if model unavailable
        """
        model = self.load_model(sport, version)
        if model is None:
            return None

        return model.predict_proba(features)

    def predict_batch(
        self,
        sport: Sport,
        features_list: list[dict[str, float]],
        version: str = "v1",
    ) -> list[dict[str, float]]:
        """Make batch predictions for a sport.

        Args:
            sport: Sport enum
            features_list: List of feature dictionaries
            version: Model version string

        Returns:
            List of prediction dictionaries (None predictions filtered out)
        """
        predictions: list[dict[str, float]] = []
        for features in features_list:
            pred = self.predict(sport, features, version)
            if pred is not None:
                predictions.append(pred)
        return predictions

    def get_available_models(self) -> list[str]:
        """Get list of all available models.

        Returns:
            List of sport:version strings
        """
        return list(self._models.keys())

    def get_model_info(self, sport: Sport, version: str = "v1") -> dict[str, Any] | None:
        """Get metadata about a model.

        Args:
            sport: Sport enum
            version: Model version string

        Returns:
            Dictionary with model metadata, or None if model not loaded
        """
        model = self._models.get(f"{sport.value}:{version}")
        if model is None:
            return None

        return {
            "sport": model.metadata.sport,
            "model_type": model.metadata.model_type,
            "version": model.metadata.version,
            "feature_schema_version": model.metadata.feature_schema_version,
            "feature_count": model.metadata.feature_count,
            "last_loaded_at": model.metadata.last_loaded_at,
            "is_loaded": model.metadata.is_loaded,
        }

    def list_loaded_models(self) -> list[dict[str, Any]]:
        """List all loaded models with their metadata.

        Returns:
            List of model metadata dictionaries
        """
        return [
            {
                "sport": model.metadata.sport,
                "model_type": model.metadata.model_type,
                "version": model.metadata.version,
                "feature_count": model.metadata.feature_count,
                "last_loaded_at": model.metadata.last_loaded_at,
            }
            for key, model in self._models.items()
        ]

    def clear_cache(self) -> None:
        """Clear the model cache."""
        self._models.clear()
        self._loading_errors.clear()
        logger.info("Model cache cleared")


# Global loader instance
_loader: BaselineModelLoader | None = None


def get_model_loader(project_root: Path | None = None) -> BaselineModelLoader:
    """Get or create the global model loader.

    Args:
        project_root: Path to project root. Defaults to ../

    Returns:
        Global BaselineModelLoader instance
    """
    global _loader
    if _loader is None:
        _loader = BaselineModelLoader(project_root)
    return _loader


if __name__ == "__main__":
    # Simple test when run directly
    import sys

    logging.basicConfig(level=logging.INFO)

    loader = get_model_loader()
    project_root = loader.project_root


    # Try to load models
    for sport in Sport:
        version = "v1"
        model = loader.load_model(sport, version)

        if model:

            # Test prediction
            test_features = dict.fromkeys(model.feature_names[:5], 0.5)
            pred = model.predict_proba(test_features)
        else:
            pass

    # List all loaded models
