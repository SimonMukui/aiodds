"""Tennis sports module.

Provides tennis-specific feature engineering, models, and baseline prediction
engines for match analysis and probability prediction.

Following the same patterns as volleyball, basketball, and cricket sports modules.
"""

from app.sports.tennis.baseline_engine import TennisBaselineModel, register_tennis_baseline_model
from app.sports.tennis.features import TennisFeatureBuilder, TennisMatchFeatures
from app.sports.tennis.models import CourtSurface, TennisMatchState, TennisPlayerRating

__all__ = [
    "TennisMatchFeatures",
    "TennisFeatureBuilder",
    "TennisMatchState",
    "TennisPlayerRating",
    "CourtSurface",
    "TennisBaselineModel",
    "register_tennis_baseline_model",
]
