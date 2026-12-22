"""Soccer-specific models and enums.

This module provides soccer-specific schemas and utilities for match state
and team ratings. Database models are defined in app.models.base to avoid
duplication.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class SoccerMatchState:
    """Soccer match state representation.

    Note: This is a placeholder class. The actual database model is
    SoccerMatchStateModel in base/models.py.
    """

    def __init__(
        self,
        match_id: str | None = None,
        current_minute: int = 0,
        home_goals: int = 0,
        away_goals: int = 0,
        home_penalty_goals: int = 0,
        away_penalty_goals: int = 0,
    ):
        self.match_id = match_id
        self.current_minute = current_minute
        self.home_goals = home_goals
        self.away_goals = away_goals
        self.home_penalty_goals = home_penalty_goals
        self.away_penalty_goals = away_penalty_goals


class SoccerTeamRating(BaseModel):
    """Pydantic schema for soccer team ratings."""

    team_id: str
    overall_rating: float = 1500.0
    attack_rating: float = 1500.0
    defense_rating: float = 1500.0
    home_advantage: float = 25.0
    recent_form: float = 0.0
    matches_analyzed: int = 0
    rating_confidence: float = 0.5

    model_config = ConfigDict(from_attributes=True)


class SoccerMatchPrediction(BaseModel):
    """Schema for soccer match predictions."""

    home_win_prob: float = 0.3333
    draw_prob: float = 0.3333
    away_win_prob: float = 0.3333
    model_implied_odds: float = 1.0

    model_config = ConfigDict(from_attributes=True)

    @property
    def total_prob(self) -> float:
        """Sum of all probabilities."""
        return self.home_win_prob + self.draw_prob + self.away_win_prob

    def normalize(self) -> None:
        """Normalize probabilities to sum to 1."""
        total = self.total_prob
        if total > 0:
            self.home_win_prob /= total
            self.draw_prob /= total
            self.away_win_prob /= total


# Backreferences for database models
