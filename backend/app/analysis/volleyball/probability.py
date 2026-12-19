"""Volleyball probability models for match and set prediction."""
import math
from dataclasses import dataclass
from datetime import UTC, datetime

import numpy as np
from pydantic import BaseModel, ConfigDict, Field


@dataclass
class SetState:
    """Current state of a volleyball set."""
    home_points: int = 0
    away_points: int = 0
    is_tiebreak: bool = False
    home_leader: bool = False  # True if home leading


class PredictionLengthMismatchError(ValueError):
    """Raised when predictions and outcomes lists have different lengths."""

    def __init__(self, message: str = "Predictions and outcomes length mismatch"):
        super().__init__(message)


# Constants for probability calculations
MATCH_LENGTH = 3  # Sets to win a match
MAX_SET_POINTS = 25  # Maximum points in a regular set
MAX_TIEBREAK_POINTS = 15  # Maximum points in a tiebreak


class VolleyballProbabilityModel:
    """Probability model for volleyball match and set outcomes.

    Uses a combination of:
    - Point differential logistic regression
    - Elo rating adjustments
    - Momentum and pressure factors
    - Set progression analysis
    """

    def __init__(self, base_home_advantage: float = 0.05):
        """Initialize the volleyball probability model.

        Args:
            base_home_advantage: Base probability boost for home team (default 5%)
        """
        self.base_home_advantage = base_home_advantage
        self.k_factor = 20.0  # Rating update factor

    def set_probability(
        self,
        home_points: int,
        away_points: int,
        home_rating: float,
        away_rating: float,
        is_tiebreak: bool = False,
    ) -> float:
        """Calculate probability of home team winning the current set.

        Args:
            home_points: Current home team points
            away_points: Current away team points
            home_rating: Home team rating (Elo style)
            away_rating: Away team rating (Elo style)
            is_tiebreak: Whether this is a tiebreak set

        Returns:
            Probability home team wins the set (0-1)
        """
        # Rating-based probability
        rating_prob = self._rating_probability(home_rating, away_rating)

        # Point differential adjustment
        point_diff = home_points - away_points
        total_points = home_points + away_points

        # Logistic model for point differential
        # More weight given as points increase
        weight = min(total_points / MAX_SET_POINTS, 1.0)

        # Point differential effect (sigmoid)
        diff_factor = self._point_diff_factor(point_diff, is_tiebreak)

        # Combine rating and point differential
        point_prob = 1 / (1 + math.exp(-diff_factor))

        # Weight based on how much has been played
        final_prob = rating_prob * (1 - weight) + point_prob * weight

        # Apply home advantage boost
        return min(0.99, max(0.01, final_prob + self.base_home_advantage * 0.5))

    def _rating_probability(self, rating_a: float, rating_b: float) -> float:
        """Convert Elo ratings to win probability using logistic function."""
        # Standard Elo formula
        return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

    def _point_diff_factor(self, point_diff: int, is_tiebreak: bool) -> float:
        """Calculate logistic factor from point differential.

        In volleyball, a 1-point difference is significant, especially at high scores.
        """
        # Tiebreak sets are 15 points, regular sets are 25
        max_points = MAX_TIEBREAK_POINTS if is_tiebreak else MAX_SET_POINTS

        # Normalize point diff (-1 to 1 scale)
        normalized = point_diff / max_points

        # Apply logistic function with scaling
        # At 10-10 in tiebreak, small diff is huge
        scale = 4.0 if is_tiebreak else 2.5
        return scale * normalized

    def set_pressure_factor(
        self,
        sets_behind: int,
        sets_ahead: int,
        is_final_set: bool = False,
    ) -> tuple[float, float]:
        """Calculate pressure adjustment factors for both teams.

        Args:
            sets_behind: Sets team is behind
            sets_ahead: Sets team is ahead
            is_final_set: Whether this is a deciding set

        Returns:
            Tuple of (home_pressure_mult, away_pressure_mult)
            Values > 1 increase win probability when leading, < 1 decrease when behind
        """
        # Pressure increases as you get closer to winning
        if sets_behind > 0:
            # Behind team gets pressure boost (underdog effect)
            pressure_boost = 1.0 + (sets_behind * 0.05)
            return 1.0 / pressure_boost, pressure_boost
        if sets_ahead > 0:
            # Ahead team gets slight pressure (can't relax)
            pressure_penalty = 1.0 - (sets_ahead * 0.02)
            return pressure_penalty, 1.0 / pressure_penalty

        return 1.0, 1.0

    def calculate_set_sequence_probability(
        self,
        set_probabilities: list[float],
        sets_to_win: int = MATCH_LENGTH,
    ) -> float:
        """Calculate overall match probability from set-by-set probabilities.

        Uses dynamic programming to compute the exact probability of winning
        the match based on independent set probabilities.

        Args:
            set_probabilities: List of probabilities for each set
            sets_to_win: Number of sets needed to win match

        Returns:
            Overall probability home team wins the match
        """
        n_sets = len(set_probabilities)

        # DP table: dp[home_sets][away_sets] = probability
        dp = {}

        # Base cases
        for h in range(sets_to_win + 1):
            for a in range(sets_to_win + 1):
                dp[(h, a)] = 0.0

        dp[(0, 0)] = 1.0

        # Fill DP table
        for home_wins in range(sets_to_win + 1):
            for away_wins in range(sets_to_win + 1):
                if dp[(home_wins, away_wins)] == 0:
                    continue

                set_idx = home_wins + away_wins
                if set_idx >= n_sets:
                    continue

                set_prob = set_probabilities[set_idx]

                # Home wins this set
                if home_wins + 1 < sets_to_win:
                    dp[(home_wins + 1, away_wins)] += dp[(home_wins, away_wins)] * set_prob

                # Away wins this set
                if away_wins + 1 < sets_to_win:
                    dp[(home_wins, away_wins + 1)] += dp[(home_wins, away_wins)] * (1 - set_prob)

        # Sum all terminal states where home won
        # Home wins match when home has won sets_to_win sets before away
        total = 0.0
        for h in range(sets_to_win):
            total += dp.get((h, sets_to_win - 1), 0.0)

        return total

    def calculate_match_probability_from_state(  # noqa: PLR0913, PLR0917
        self,
        sets_won_home: int,
        sets_won_away: int,
        current_set_points_home: int,
        current_set_points_away: int,
        home_rating: float,
        away_rating: float,
        home_rotation: int = 1,
        away_rotation: int = 1,
    ) -> float:
        """Calculate match probability from current match state.

        This is the main entry point for live probability calculation.
        """
        # Current set probability
        current_set_prob = self.set_probability(
            home_points=current_set_points_home,
            away_points=current_set_points_away,
            home_rating=home_rating,
            away_rating=away_rating,
        )

        # Build set probability sequence
        set_probs = []
        set_probs.extend([1.0] * sets_won_home)  # Home won these sets
        set_probs.extend([0.0] * sets_won_away)  # Away won these sets

        # Add current set (or remaining sets if match over)
        if sets_won_home < MATCH_LENGTH and sets_won_away < MATCH_LENGTH:
            # Adjust for rotation advantage
            rotation_adj = 0.01 * (home_rotation - away_rotation)
            set_probs.append(min(0.99, max(0.01, current_set_prob + rotation_adj)))

        # Calculate match probability
        return self.calculate_set_sequence_probability(set_probs)

    def update_elo_rating(
        self,
        current_rating: float,
        opponent_rating: float,
        outcome: float,  # 1 = win, 0 = loss, 0.5 = draw
        k_factor: float | None = None,
    ) -> float:
        """Update Elo rating after a match."""
        if k_factor is None:
            k_factor = self.k_factor

        expected = self._rating_probability(current_rating, opponent_rating)
        return current_rating + k_factor * (outcome - expected)


class VolleyballMatchProbabilityModel(BaseModel):
    """Pydantic model for volleyball probability calculations."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "description": "Volleyball match probability model output"
        }
    )

    home_team_id: str
    away_team_id: str
    home_score: int
    away_score: int
    current_set: int
    home_rating: float = 1500.0
    away_rating: float = 1500.0
    home_rotation: int = 1
    away_rotation: int = 1
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

    home_win_probability: float
    away_win_probability: float = 0.0
    set_probabilities: list[float]
    is_match_over: bool = False
    winning_team: str | None = None

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "description": "Volleyball match probability calculation result"
        }
    )


@dataclass
class ProbabilityRequest:
    """Request for probability calculation."""
    home_points: int  # Current set points - home
    away_points: int  # Current set points - away
    sets_won_home: int  # Sets already won by home
    sets_won_away: int  # Sets already won by away
    home_rating: float
    away_rating: float
    is_tiebreak: bool = False
    home_rotation: int = 1
    away_rotation: int = 1

    def to_model(self) -> VolleyballProbabilityModel:
        """Convert to Pydantic model."""
        return VolleyballProbabilityModel(
            home_team_id=f"team_{self.home_rating}_{self.away_rating}",
            away_team_id=f"team_{self.away_rating}_{self.home_rating}",
            home_score=self.sets_won_home,
            away_score=self.sets_won_away,
            current_set=self.sets_won_home + self.sets_won_away + 1,
            home_rating=self.home_rating,
            away_rating=self.away_rating,
            home_rotation=self.home_rotation,
            away_rotation=self.away_rotation,
        )


def calculate_odds_from_probability(probability: float) -> float:
    """Convert probability to decimal odds.

    Args:
        probability: Win probability (0-1)

    Returns:
        Decimal odds (e.g., 2.5)
    """
    if probability <= 0:
        return float("inf")
    if probability >= 1:
        return 1.0
    return 1.0 / probability


def probability_to_implied_probability(odds: float) -> float:
    """Convert decimal odds to implied probability.

    Args:
        odds: Decimal odds

    Returns:
        Implied probability (0-1)
    """
    if odds <= 1:
        return 1.0
    return 1.0 / odds


def calculate_brier_score(
    predicted_probs: list[float],
    actual_outcomes: list[int],
) -> float:
    """Calculate Brier score for probability calibration.

    Lower is better (0 = perfect, 1 = worst).

    Args:
        predicted_probs: Predicted probabilities
        actual_outcomes: Actual outcomes (1 = home win, 0 = away win)

    Returns:
        Brier score
    """
    if len(predicted_probs) != len(actual_outcomes):
        raise PredictionLengthMismatchError

    n = len(predicted_probs)
    if n == 0:
        return 0.0

    squared_errors = sum(
        (p - a) ** 2 for p, a in zip(predicted_probs, actual_outcomes, strict=False)
    )

    return squared_errors / n


def calculate_log_loss(
    predicted_probs: list[float],
    actual_outcomes: list[int],
    epsilon: float = 1e-15,
) -> float:
    """Calculate log loss for probability calibration.

    Lower is better.

    Args:
        predicted_probs: Predicted probabilities
        actual_outcomes: Actual outcomes (1 = home win, 0 = away win)
        epsilon: Small value to avoid log(0)

    Returns:
        Log loss
    """
    if len(predicted_probs) != len(actual_outcomes):
        raise PredictionLengthMismatchError

    n = len(predicted_probs)
    if n == 0:
        return 0.0

    # Clip probabilities to avoid log(0)
    probs = [max(epsilon, min(1 - epsilon, p)) for p in predicted_probs]

    return -sum(
        a * math.log(p) + (1 - a) * math.log(1 - p)
        for p, a in zip(probs, actual_outcomes, strict=False)
    ) / n


def reliability_diagram(
    predicted_probs: list[float],
    actual_outcomes: list[int],
    n_bins: int = 10,
) -> dict[str, list[float]]:
    """Generate reliability diagram data for calibration analysis.

    Args:
        predicted_probs: Predicted probabilities
        actual_outcomes: Actual outcomes (1 = home win, 0 = away win)
        n_bins: Number of bins

    Returns:
        Dictionary with 'predicted' and 'actual' probability arrays
    """
    if len(predicted_probs) != len(actual_outcomes):
        raise PredictionLengthMismatchError

    if not predicted_probs:
        return {"predicted": [], "actual": []}

    bin_edges = np.linspace(0, 1, n_bins + 1)
    bin_predicted = []
    bin_actual = []

    for i in range(n_bins):
        lower = bin_edges[i]
        upper = bin_edges[i + 1]

        # Find samples in this bin
        mask = np.array(predicted_probs) >= lower
        if i < n_bins - 1:
            mask &= np.array(predicted_probs) < upper
        else:
            mask &= np.array(predicted_probs) <= upper

        indices = np.where(mask)[0]

        if len(indices) > 0:
            avg_predicted = np.mean([predicted_probs[j] for j in indices])
            avg_actual = np.mean([actual_outcomes[j] for j in indices])
            bin_predicted.append(avg_predicted)
            bin_actual.append(avg_actual)
        else:
            bin_predicted.append((lower + upper) / 2)
            bin_actual.append(0.5)

    return {
        "predicted": bin_predicted,
        "actual": bin_actual,
    }


# Initialize default model
default_model = VolleyballProbabilityModel()


def get_default_model() -> VolleyballProbabilityModel:
    """Get the default volleyball probability model."""
    return default_model
