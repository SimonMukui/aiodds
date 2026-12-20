"""Soccer-specific feature engineering and builder.

This module provides the SoccerMatchFeatures dataclass (35 features) and
SoccerFeatureBuilder class implementing build_features method, following
the patterns established in tennis/features.py and basketball/features.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class SoccerMatchFeatures:
    """Dataclass representing 35 features for soccer match analysis.

    Features include team strength ratings, form, goal statistics,
    head-to-head history, and league context used for pre-match and
    live prediction models.

    Derived properties (strength_diff) are computed in __post_init__
    from the input fields.
    """

    # Team strength ratings
    home_strength_rating: float = 1500.0
    away_strength_rating: float = 1500.0
    strength_diff: float = 0.0

    def __post_init__(self) -> None:
        """Compute derived property values after initialization.

        Uses the "compute if at default value" pattern: derived fields are
        computed only if they are at their sentinel default values (0.0).
        This allows derived fields to be passed directly when explicitly set.
        """
        # Strength difference - compute only if at default
        if self.strength_diff == 0.0:
            object.__setattr__(self, 'strength_diff', self.home_strength_rating - self.away_strength_rating)

    # Home/away form (last 5 matches)
    home_form_last_5: float = 0.0  # Points per game (0-3)
    away_form_last_5: float = 0.0
    home_unbeaten_run: int = 0
    away_unbeaten_run: int = 0

    # Recent results (last 5-10)
    home_recent_wins: int = 0
    away_recent_wins: int = 0
    home_recent_draws: int = 0
    away_recent_draws: int = 0
    home_recent_losses: int = 0
    away_recent_losses: int = 0

    # Goal statistics (last 5-10 matches)
    home_goals_scored_last_5: float = 0.0
    away_goals_scored_last_5: float = 0.0
    home_goals_conceded_last_5: float = 0.0
    away_goals_conceded_last_5: float = 0.0
    home_goal_diff_last_5: float = 0.0
    away_goal_diff_last_5: float = 0.0

    # Head-to-head
    h2h_home_wins: int = 0
    h2h_away_wins: int = 0
    h2h_draws: int = 0
    h2h_total_goals_avg: float = 0.0
    h2h_home_goals_avg: float = 0.0
    h2h_away_goals_avg: float = 0.0

    # Over/under trends
    home_over_2_5_pct: float = 0.0
    away_over_2_5_pct: float = 0.0
    home_both_teams_to_score_pct: float = 0.0
    away_both_teams_to_score_pct: float = 0.0

    # League position
    home_league_position: int = 10
    away_league_position: int = 10
    position_diff: int = 0

    # Motivation/context
    home_motivation_factor: float = 1.0
    away_motivation_factor: float = 1.0

    # Match context
    home_rest_days: int = 7
    away_rest_days: int = 7
    home_travel_distance: float = 0.0
    away_travel_distance: float = 0.0

    # Match importance
    match_importance: float = 1.0

    # Current match state (for live prediction)
    home_goals_scored: int = 0
    away_goals_scored: int = 0
    match_time_minutes: int = 0

    def to_model_input(self) -> List[float]:
        """Convert the 35 features to a flat list for model prediction.

        Returns:
            List of 35 float values in the order expected by the model.
        """
        return [
            # Team strength ratings (3)
            float(self.home_strength_rating),
            float(self.away_strength_rating),
            float(self.strength_diff),

            # Home/away form (4)
            float(self.home_form_last_5),
            float(self.away_form_last_5),
            float(self.home_unbeaten_run),
            float(self.away_unbeaten_run),

            # Recent results (6)
            float(self.home_recent_wins),
            float(self.away_recent_wins),
            float(self.home_recent_draws),
            float(self.away_recent_draws),
            float(self.home_recent_losses),
            float(self.away_recent_losses),

            # Goal statistics (6)
            float(self.home_goals_scored_last_5),
            float(self.away_goals_scored_last_5),
            float(self.home_goals_conceded_last_5),
            float(self.away_goals_conceded_last_5),
            float(self.home_goal_diff_last_5),
            float(self.away_goal_diff_last_5),

            # Head-to-head (6)
            float(self.h2h_home_wins),
            float(self.h2h_away_wins),
            float(self.h2h_draws),
            float(self.h2h_total_goals_avg),
            float(self.h2h_home_goals_avg),
            float(self.h2h_away_goals_avg),

            # Over/under trends (4)
            float(self.home_over_2_5_pct),
            float(self.away_over_2_5_pct),
            float(self.home_both_teams_to_score_pct),
            float(self.away_both_teams_to_score_pct),

            # League position (3)
            float(self.home_league_position),
            float(self.away_league_position),
            float(self.position_diff),

            # Motivation/context (2)
            float(self.home_motivation_factor),
            float(self.away_motivation_factor),

            # Match importance (1)
            float(self.match_importance),
        ]

    @property
    def feature_count(self) -> int:
        """Return the total number of features (should be 35)."""
        return len(self.to_model_input())


class SoccerFeatureBuilder:
    """Builder class for constructing SoccerMatchFeatures from match data.

    Implements the build_features method that takes match information,
    match state, and team ratings to produce a populated
    SoccerMatchFeatures dataclass with all 35 features.
    """

    @staticmethod
    def build_features(
        home_rating: float,
        away_rating: float,
        h2h_data: Dict[str, Any],
        home_form: Dict[str, Any],
        away_form: Dict[str, Any],
        match_context: Dict[str, Any],
        match_importance: float = 1.0,
    ) -> SoccerMatchFeatures:
        """Build a SoccerMatchFeatures dataclass from individual components.

        Args:
            home_rating: Home team's rating
            away_rating: Away team's rating
            h2h_data: Head-to-head match history
            home_form: Home team's form data
            away_form: Away team's form data
            match_context: General match context data
            match_importance: Match importance factor (0.0 to 1.0)

        Returns:
            SoccerMatchFeatures dataclass with all 35 features populated.
        """
        # Calculate derived features
        strength_diff = home_rating - away_rating

        return SoccerMatchFeatures(
            home_strength_rating=home_rating,
            away_strength_rating=away_rating,
            strength_diff=strength_diff,
            home_form_last_5=home_form.get("points_avg", 0.0),
            away_form_last_5=away_form.get("points_avg", 0.0),
            home_unbeaten_run=home_form.get("wins", 0),
            away_unbeaten_run=away_form.get("wins", 0),
            home_recent_wins=home_form.get("wins", 0),
            away_recent_wins=away_form.get("wins", 0),
            home_recent_draws=home_form.get("draws", 0),
            away_recent_draws=away_form.get("draws", 0),
            home_recent_losses=home_form.get("losses", 0),
            away_recent_losses=away_form.get("losses", 0),
            home_goals_scored_last_5=home_form.get("goals_scored", 0.0),
            away_goals_scored_last_5=away_form.get("goals_scored", 0.0),
            home_goals_conceded_last_5=home_form.get("goals_conceded", 0.0),
            away_goals_conceded_last_5=away_form.get("goals_conceded", 0.0),
            home_goal_diff_last_5=home_form.get("goal_diff", 0.0),
            away_goal_diff_last_5=away_form.get("goal_diff", 0.0),
            h2h_home_wins=h2h_data.get("home_wins", 0),
            h2h_away_wins=h2h_data.get("away_wins", 0),
            h2h_draws=h2h_data.get("draws", 0),
            h2h_total_goals_avg=h2h_data.get("goals_avg", 0.0),
            h2h_home_goals_avg=h2h_data.get("home_goals_avg", 0.0),
            h2h_away_goals_avg=h2h_data.get("away_goals_avg", 0.0),
            home_over_2_5_pct=home_form.get("over_2_5_pct", 0.0),
            away_over_2_5_pct=away_form.get("over_2_5_pct", 0.0),
            home_both_teams_to_score_pct=home_form.get("btts_pct", 0.0),
            away_both_teams_to_score_pct=away_form.get("btts_pct", 0.0),
            home_league_position=match_context.get("home_pos", 10),
            away_league_position=match_context.get("away_pos", 10),
            position_diff=match_context.get("home_pos", 10) - match_context.get("away_pos", 10),
            home_motivation_factor=match_context.get("home_motivation", 1.0),
            away_motivation_factor=match_context.get("away_motivation", 1.0),
            home_rest_days=match_context.get("home_rest_days", 7),
            away_rest_days=match_context.get("away_rest_days", 7),
            home_travel_distance=match_context.get("home_travel_distance", 0.0),
            away_travel_distance=match_context.get("away_travel_distance", 0.0),
            match_importance=match_importance,
        )