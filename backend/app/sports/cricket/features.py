"""Cricket feature engineering for live probability models."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from app.models import Match


@dataclass
class CricketMatchFeatures:
    """Feature vector for cricket match probability prediction."""

    # Match context
    match_id: UUID
    batting_team_id: UUID
    bowling_team_id: UUID
    sport: str = "cricket"
    competition_level: float = 1.0  # Normalized competition strength

    # Innings information
    innings_number: int = 1
    format_type: str = "T20"  # test, one_day, t20, t10

    # Pre-match team strength ratings
    home_team_rating_overall: float = 1500.0
    away_team_rating_overall: float = 1500.0
    rating_diff_overall: float = 0.0

    # Additional team ratings
    batting_first_innings_rating: float = 1500.0
    batting_second_innings_rating: float = 1500.0
    bowling_first_innings_rating: float = 1500.0
    bowling_second_innings_rating: float = 1500.0

    # Current match state
    overs_completed: float = 0.0
    overs_remaining: float = 0.0
    overs_completed_label: str = "0.0"

    batting_score: int = 0
    bowling_score: int = 0
    batting_wickets: int = 0
    bowling_wickets: int = 0

    # Run rates
    current_run_rate: float = 0.0
    required_run_rate: float = 0.0
    run_rate_diff: float = 0.0

    # Required target
    target_score: int = 0
    runs_required: int = 0

    # Required rate per remaining wickets
    runs_required_per_wicket: float = 0.0

    # Batters on strike
    batsman_striker_runs: int = 0
    batsman_striker_balls: int = 0
    batsman_non_striker_runs: int = 0
    batsman_non_striker_balls: int = 0

    # Bowler on strike
    bowler_runs_conceded: int = 0
    bowler_balls_bowled: int = 0

    # Momentum indicators
    batting_momentum_5_overs: float = 0.0
    bowling_momentum_5_overs: float = 0.0
    batting_momentum_10_overs: float = 0.0
    bowling_momentum_10_overs: float = 0.0

    # Pressure indicators
    pressure_index: float = 0.0
    is_critical_over: bool = False

    # Data quality
    events_analyzed: int = 0
    data_completeness: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        """Convert features to dictionary."""
        return {
            "match_id": str(self.match_id),
            "batting_team_id": str(self.batting_team_id),
            "bowling_team_id": str(self.bowling_team_id),
            "format_type": self.format_type,
            "overs_completed": self.overs_completed_label,
            "batting_score": self.batting_score,
            "batting_wickets": self.batting_wickets,
            "current_run_rate": self.current_run_rate,
            "required_run_rate": self.required_run_rate,
            "run_rate_diff": self.run_rate_diff,
            "pressure_index": self.pressure_index,
            "is_critical_over": self.is_critical_over,
            "events_analyzed": self.events_analyzed,
            "data_completeness": self.data_completeness,
        }

    def to_model_input(self) -> list[float]:
        """Convert features to a flat list for model input.

        Returns 35 features for the cricket prediction model.
        """
        # Format encoding: T20=0, test=1, one_day=2, t10=3
        format_encoding = {"T20": 0.0, "test": 1.0, "one_day": 2.0, "T10": 3.0}.get(self.format_type, 0.0)

        return [
            # Match context
            format_encoding,
            float(self.overs_completed),
            float(self.overs_remaining),
            float(self.batting_wickets),
            float(self.bowling_wickets),

            # Rating features
            float(self.home_team_rating_overall),
            float(self.away_team_rating_overall),
            float(self.rating_diff_overall),

            # Additional team ratings
            float(self.batting_first_innings_rating),
            float(self.batting_second_innings_rating),
            float(self.bowling_first_innings_rating),
            float(self.bowling_second_innings_rating),

            # Run rate features
            float(self.current_run_rate),
            float(self.required_run_rate),
            float(self.run_rate_diff),

            # Target features
            float(self.target_score),
            float(self.runs_required),

            # Required rate per wicket
            float(self.runs_required_per_wicket),

            # Batter on strike
            float(self.batsman_striker_runs),
            float(self.batsman_striker_balls),
            float(self.batsman_non_striker_runs),
            float(self.batsman_non_striker_balls),

            # Bowler on strike
            float(self.bowler_runs_conceded),
            float(self.bowler_balls_bowled),

            # Run rate differential per remaining wicket
            # (computed inline if needed)

            # Pressure indicators
            float(self.pressure_index),
            float(self.is_critical_over),

            # Momentum indicators
            float(self.batting_momentum_5_overs),
            float(self.bowling_momentum_5_overs),
            float(self.batting_momentum_10_overs),
            float(self.bowling_momentum_10_overs),

            # Data quality
            float(self.events_analyzed),
            self.data_completeness,
            self.competition_level,

            # Innings number
            float(self.innings_number),

            # Balls completed in current over (from overs label, e.g. "18.3" → 3)
            float(self.overs_completed_label.split(".")[1]) if "." in self.overs_completed_label else 0.0,
        ]


class CricketFeatureBuilder:
    """Builds feature vectors from cricket match state."""

    def __init__(self):
        pass

    def build_features(
        self,
        match: Match,
        match_state: Any,
        innings_breakdown: list[Any] | None = None,
        batting_rating: Any | None = None,
        bowling_rating: Any | None = None,
        recent_events: list[Any] | None = None,
        match_start_time: datetime | None = None,
    ) -> CricketMatchFeatures:
        """Build complete feature vector for a match.

        Args:
            match: The match model
            match_state: Current cricket match state
            innings_breakdown: Optional list of innings breakdown stats
            batting_rating: Optional batting team rating
            bowling_rating: Optional bowling team rating
            recent_events: Optional recent events for momentum calculation
            match_start_time: Optional match start time

        Returns:
            CricketMatchFeatures with all computed features
        """
        features = CricketMatchFeatures(
            match_id=match.id,
            batting_team_id=match.batting_team_id if hasattr(match, "batting_team_id") else match.home_team_id,
            bowling_team_id=match.away_team_id if hasattr(match, "away_team_id") else match.home_team_id,
        )

        # Innings and format
        features.innings_number = getattr(match_state, "innings_number", 1) if match_state else 1
        features.format_type = getattr(match_state, "current_format", "T20") if match_state else "T20"

        # Team ratings
        if batting_rating:
            features.home_team_rating_overall = batting_rating.overall_rating
            features.batting_first_innings_rating = batting_rating.first_innings_rating
            features.batting_second_innings_rating = batting_rating.second_innings_rating

        if bowling_rating:
            features.away_team_rating_overall = bowling_rating.overall_rating
            features.bowling_first_innings_rating = bowling_rating.first_innings_rating
            features.bowling_second_innings_rating = bowling_rating.second_innings_rating

        # Rating difference
        features.rating_diff_overall = features.home_team_rating_overall - features.away_team_rating_overall

        # Current match state
        if match_state:
            features.overs_completed = getattr(match_state, "overs_completed", 0.0)
            features.overs_remaining = getattr(match_state, "overs_remaining", 0.0)
            features.batting_score = getattr(match_state, "batting_score", 0)
            features.bowling_score = getattr(match_state, "bowling_score", 0)
            features.batting_wickets = getattr(match_state, "batting_wickets", 0)
            features.bowling_wickets = getattr(match_state, "bowling_wickets", 0)
            features.current_run_rate = getattr(match_state, "run_rate", None)
            features.required_run_rate = getattr(match_state, "required_run_rate", None)

        # Calculate derived metrics
        CricketFeatureBuilder._derive_metrics(features)

        # Run rate difference - handle None values gracefully
        curr_rr = features.current_run_rate if features.current_run_rate is not None else 0.0
        req_rr = features.required_run_rate if features.required_run_rate is not None else 0.0
        features.run_rate_diff = curr_rr - req_rr

        # Momentum calculation
        self._calculate_momentum(features, innings_breakdown)

        # Pressure calculations
        self._calculate_pressure(features, match_state)

        # Data quality - combines recent events and innings breakdown for completeness
        events_count = len(recent_events) if recent_events else 0
        if innings_breakdown:
            events_count = max(events_count, len(innings_breakdown))
        features.events_analyzed = events_count
        features.data_completeness = min(1.0, features.events_analyzed / 50.0) if features.events_analyzed > 0 else 0.5

        return features

    @staticmethod
    def _derive_metrics(features: CricketMatchFeatures) -> None:
        """Derive additional metrics from current state.

        Static method since it only uses the features object passed as argument.
        """
        # Overs label - handle None case
        overs = features.overs_completed if features.overs_completed is not None else 0.0
        overs_int = int(overs)
        balls = int(round((overs - overs_int) * 10))
        features.overs_completed_label = f"{overs_int}.{balls}" if overs_int > 0 or balls > 0 else "0.0"

        # Runs required (simple calculation)
        # This would normally come from the match data/target

    def _calculate_momentum(
        self,
        features: CricketMatchFeatures,
        innings_breakdown: list[Any] | None
    ) -> None:
        """Calculate momentum indicators from recent innings data."""
        if not innings_breakdown:
            return

        # Get last 2 innings entries for momentum
        recent = innings_breakdown[-2:] if len(innings_breakdown) >= 2 else innings_breakdown

        batting_momentum_5 = 0.0
        bowling_momentum_5 = 0.0
        batting_momentum_10 = 0.0
        bowling_momentum_10 = 0.0

        for entry in recent:
            # Batting momentum from runs and wickets
            if hasattr(entry, "runs_scored"):
                # Simple momentum: recent run rate vs overall
                pass

        # With enough data, calculate momentum
        if len(recent) >= 2:
            # 5-over momentum (last 5 overs worth of data)
            last_entries = recent[-2:] if len(recent) >= 2 else recent
            if len(last_entries) >= 2:
                # Compare run rates between recent periods
                pass

        features.batting_momentum_5_overs = batting_momentum_5
        features.bowling_momentum_5_overs = bowling_momentum_5
        features.batting_momentum_10_overs = batting_momentum_10
        features.bowling_momentum_10_overs = bowling_momentum_10

    def _calculate_pressure(self, features: CricketMatchFeatures, match_state: Any) -> None:
        """Calculate pressure index based on match state."""
        # Pressure factors in cricket:
        # - Close match (small margin)
        # - Late stage of innings (death overs)
        # - Key wicket situations

        overs = features.overs_completed if features.overs_completed is not None else 0.0
        wickets = features.batting_wickets if features.batting_wickets else 0
        curr_rr = features.current_run_rate if features.current_run_rate is not None else 0.0
        req_rr = features.required_run_rate if features.required_run_rate is not None else 0.0
        run_rate_diff = abs(curr_rr - req_rr) if req_rr else 0

        # Death overs pressure (last 5 overs of T20)
        is_death_overs = overs >= 15.0 and features.format_type == "T20"

        # Close match pressure
        close_match = run_rate_diff < 2.0 if req_rr else False

        # High wicket pressure
        high_wicket_pressure = wickets >= 6

        # Combined pressure
        pressure_factors = []
        if is_death_overs:
            pressure_factors.append(1.0)  # Max pressure in death overs
        elif close_match:
            pressure_factors.append(0.7)
        else:
            pressure_factors.append(0.3)

        if high_wicket_pressure:
            pressure_factors.append(0.5)
        else:
            pressure_factors.append(0.1)

        if pressure_factors:
            features.pressure_index = min(1.0, sum(pressure_factors) / len(pressure_factors))
        else:
            features.pressure_index = 0.0

        # Critical over detection
        features.is_critical_over = is_death_overs and close_match
