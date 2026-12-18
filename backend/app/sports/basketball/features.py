"""Basketball feature engineering for live probability models."""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from app.models import Match


@dataclass
class BasketballMatchFeatures:
    """Feature vector for basketball match probability prediction."""

    # Match context
    match_id: UUID
    home_team_id: UUID
    away_team_id: UUID
    sport: str = "basketball"
    competition_level: float = 1.0  # Normalized competition strength

    # Pre-match team strength ratings
    home_team_rating_overall: float = 1500.0
    away_team_rating_overall: float = 1500.0
    rating_diff_overall: float = 0.0

    # Additional team ratings
    home_attack_rating: float = 1500.0
    away_attack_rating: float = 1500.0
    home_defense_rating: float = 1500.0
    away_defense_rating: float = 1500.0
    form_diff: float = 0.0

    # Current match state
    current_quarter: int = 1
    quarters_to_play: int = 4
    max_quarters: int = 4
    home_score: int = 0
    away_score: int = 0
    point_diff: int = 0
    is_overtime: bool = False

    # Time information
    period_clock: int = 0  # seconds remaining in quarter
    shot_clock: int = 24

    # Shooting efficiency
    home_shooting_pct: float = 0.0
    away_shooting_pct: float = 0.0
    home_three_pct: float = 0.0
    away_three_pct: float = 0.0
    home_free_pct: float = 0.0
    away_free_pct: float = 0.0

    # Rebounding
    home_offensive_rebounds: int = 0
    away_offensive_rebounds: int = 0
    home_defensive_rebounds: int = 0
    away_defensive_rebounds: int = 0

    # Turnovers and hustle
    home_turnovers: int = 0
    away_turnovers: int = 0
    home_steals: int = 0
    away_steals: int = 0
    home_blocks: int = 0
    away_blocks: int = 0

    # Assists
    home_assists: int = 0
    away_assists: int = 0

    # Fouls
    home_personal_fouls: int = 0
    away_personal_fouls: int = 0

    # Momentum indicators
    home_momentum_5_possessions: float = 0.0
    away_momentum_5_possessions: float = 0.0
    home_momentum_10_possessions: float = 0.0
    away_momentum_10_possessions: float = 0.0

    # Pressure indicators
    home_pressure_index: float = 0.0
    away_pressure_index: float = 0.0

    # Data quality
    events_analyzed: int = 0
    data_completeness: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert features to dictionary."""
        return {
            "match_id": str(self.match_id),
            "home_team_id": str(self.home_team_id),
            "away_team_id": str(self.away_team_id),
            "home_team_rating_overall": self.home_team_rating_overall,
            "away_team_rating_overall": self.away_team_rating_overall,
            "rating_diff_overall": self.rating_diff_overall,
            "current_quarter": self.current_quarter,
            "point_diff": self.point_diff,
            "is_overtime": self.is_overtime,
            "period_clock": self.period_clock,
            "home_score": self.home_score,
            "away_score": self.away_score,
            "home_shooting_pct": self.home_shooting_pct,
            "away_shooting_pct": self.away_shooting_pct,
            "home_three_pct": self.home_three_pct,
            "away_three_pct": self.away_three_pct,
            "home_free_pct": self.home_free_pct,
            "away_free_pct": self.away_free_pct,
            "home_pressure_index": self.home_pressure_index,
            "away_pressure_index": self.away_pressure_index,
            "events_analyzed": self.events_analyzed,
            "data_completeness": self.data_completeness,
        }

    def to_model_input(self) -> List[float]:
        """Convert features to a flat list for model input.

        Returns 35 features for the basketball prediction model.
        """
        return [
            # Match context
            float(self.current_quarter),
            float(self.point_diff),
            int(self.is_overtime),

            # Rating features
            float(self.home_team_rating_overall),
            float(self.away_team_rating_overall),
            float(self.rating_diff_overall),

            # Shooting efficiency
            float(self.home_shooting_pct),
            float(self.away_shooting_pct),
            float(self.home_three_pct),
            float(self.away_three_pct),
            float(self.home_free_pct),
            float(self.away_free_pct),

            # Rebounding
            float(self.home_offensive_rebounds),
            float(self.away_offensive_rebounds),
            float(self.home_defensive_rebounds),
            float(self.away_defensive_rebounds),

            # Turnovers and hustle
            float(self.home_turnovers),
            float(self.away_turnovers),
            float(self.home_steals),
            float(self.away_steals),
            float(self.home_blocks),
            float(self.away_blocks),

            # Assists
            float(self.home_assists),
            float(self.away_assists),

            # Fouls
            float(self.home_personal_fouls),
            float(self.away_personal_fouls),

            # Momentum indicators
            float(self.home_momentum_5_possessions),
            float(self.away_momentum_5_possessions),
            float(self.home_momentum_10_possessions),
            float(self.away_momentum_10_possessions),

            # Pressure indicators
            float(self.home_pressure_index),
            float(self.away_pressure_index),

            # Data quality
            float(self.events_analyzed),
            self.data_completeness,
            self.competition_level,
        ]


class BasketballFeatureBuilder:
    """Builds feature vectors from basketball match state."""

    def __init__(self):
        pass

    def build_features(
        self,
        match: Match,
        match_state: Any,
        set_stats: Optional[List[Any]] = None,
        home_rating: Optional[Any] = None,
        away_rating: Optional[Any] = None,
        recent_events: Optional[List[Any]] = None,
        match_start_time: Optional[datetime] = None,
    ) -> BasketballMatchFeatures:
        """Build complete feature vector for a match.

        Args:
            match: The match model
            match_state: Current basketball match state
            set_stats: Optional list of quarter statistics
            home_rating: Optional home team rating
            away_rating: Optional away team rating
            recent_events: Optional recent events for momentum calculation
            match_start_time: Optional match start time

        Returns:
            BasketballMatchFeatures with all computed features
        """
        features = BasketballMatchFeatures(
            match_id=match.id,
            home_team_id=match.home_team_id,
            away_team_id=match.away_team_id,
        )

        # Team ratings
        if home_rating:
            features.home_team_rating_overall = home_rating.overall_rating
            features.home_attack_rating = home_rating.attack_rating
            features.home_defense_rating = home_rating.defense_rating
            features.form_diff = home_rating.form_rating - (away_rating.form_rating if away_rating else 1500.0)

        if away_rating:
            features.away_team_rating_overall = away_rating.overall_rating
            features.away_attack_rating = away_rating.attack_rating
            features.away_defense_rating = away_rating.defense_rating

        # Rating difference
        features.rating_diff_overall = features.home_team_rating_overall - features.away_team_rating_overall

        # Current match state
        features.current_quarter = getattr(match_state, 'current_quarter', 1) if match_state else 1
        features.quarters_to_play = getattr(match_state, 'quarters_to_play', 4) if match_state else 4
        features.max_quarters = getattr(match_state, 'max_quarters', 4) if match_state else 4
        features.home_score = getattr(match_state, 'home_score', 0) if match_state else 0
        features.away_score = getattr(match_state, 'away_score', 0) if match_state else 0
        features.point_diff = features.home_score - features.away_score
        features.is_overtime = getattr(match_state, 'is_overtime', False) if match_state else False
        features.period_clock = getattr(match_state, 'period_clock', 0) if match_state else 0
        features.shot_clock = getattr(match_state, 'shot_clock', 24) if match_state else 24

        # Shooting efficiency from set stats
        if set_stats:
            self._calculate_shooting_efficiency(features, set_stats, match)

        # Momentum calculation
        self._calculate_momentum(features, set_stats, match)

        # Pressure calculations
        self._calculate_pressure(features, set_stats)

        # Time elapsed
        if match_start_time:
            features.period_clock = ...  # Would calculate from actual time

        # Data quality
        features.events_analyzed = len(recent_events) if recent_events else 0
        features.data_completeness = min(1.0, features.events_analyzed / 50.0) if features.events_analyzed > 0 else 0.5

        # Additional stats from set_stats
        if set_stats:
            self._calculate_additional_stats(features, set_stats)

        return features

    def _calculate_shooting_efficiency(self, features: BasketballMatchFeatures, set_stats: List[Any], match: Match) -> None:
        """Calculate shooting efficiency from quarter statistics."""
        home_stats = next((s for s in set_stats if s.quarter == 1 and hasattr(s, 'team_id') and s.team_id == match.home_team_id), None)
        away_stats = next((s for s in set_stats if s.quarter == 1 and hasattr(s, 'team_id') and s.team_id == match.away_team_id), None)

        if home_stats:
            # Field goal percentage
            if hasattr(home_stats, 'field_goals_attempted') and home_stats.field_goals_attempted > 0:
                features.home_shooting_pct = home_stats.field_goals_made / home_stats.field_goals_attempted
            if hasattr(home_stats, 'three_pointers_attempted') and home_stats.three_pointers_attempted > 0:
                features.home_three_pct = home_stats.three_pointers_made / home_stats.three_pointers_attempted
            if hasattr(home_stats, 'free_throws_attempted') and home_stats.free_throws_attempted > 0:
                features.home_free_pct = home_stats.free_throws_made / home_stats.free_throws_attempted

        if away_stats:
            if hasattr(away_stats, 'field_goals_attempted') and away_stats.field_goals_attempted > 0:
                features.away_shooting_pct = away_stats.field_goals_made / away_stats.field_goals_attempted
            if hasattr(away_stats, 'three_pointers_attempted') and away_stats.three_pointers_attempted > 0:
                features.away_three_pct = away_stats.three_pointers_made / away_stats.three_pointers_attempted
            if hasattr(away_stats, 'free_throws_attempted') and away_stats.free_throws_attempted > 0:
                features.away_free_pct = away_stats.free_throws_made / away_stats.free_throws_attempted

    def _calculate_momentum(
        self,
        features: BasketballMatchFeatures,
        set_stats: Optional[List[Any]],
        match: Match
    ) -> None:
        """Calculate momentum indicators from recent statistics."""
        if not set_stats:
            return

        # Get last 3 quarters of data
        recent = sorted(set_stats, key=lambda s: s.quarter, reverse=True)[:3]

        home_success = 0
        away_success = 0
        home_total = 0
        away_total = 0

        for stats in recent:
            if hasattr(stats, 'team_id') and stats.team_id == match.home_team_id:
                home_total += getattr(stats, 'field_goals_attempted', 0) + getattr(stats, 'turnovers', 0)
                home_success += getattr(stats, 'field_goals_made', 0) + getattr(stats, 'steals', 0) + getattr(stats, 'blocks', 0)
            elif hasattr(stats, 'team_id') and stats.team_id == match.away_team_id:
                away_total += getattr(stats, 'field_goals_attempted', 0) + getattr(stats, 'turnovers', 0)
                away_success += getattr(stats, 'field_goals_made', 0) + getattr(stats, 'steals', 0) + getattr(stats, 'blocks', 0)

        if home_total > 0 and away_total > 0:
            features.home_momentum_5_possessions = float(home_success - away_success) / max(5, home_total + away_total)
            features.away_momentum_5_possessions = float(away_success - home_success) / max(5, home_total + away_total)
        else:
            features.home_momentum_5_possessions = 0.0
            features.away_momentum_5_possessions = 0.0

        # 10-possession momentum
        if len(recent) >= 2:
            home_total_10 = sum(getattr(s, 'field_goals_attempted', 0) + getattr(s, 'turnovers', 0) for s in recent[:2])
            away_total_10 = sum(getattr(s, 'field_goals_attempted', 0) + getattr(s, 'turnovers', 0) for s in recent[:2])
            home_success_10 = sum(getattr(s, 'field_goals_made', 0) + getattr(s, 'steals', 0) + getattr(s, 'blocks', 0) for s in recent[:2])
            away_success_10 = sum(getattr(s, 'field_goals_made', 0) + getattr(s, 'steals', 0) + getattr(s, 'blocks', 0) for s in recent[:2])

            if home_total_10 > 0 and away_total_10 > 0:
                features.home_momentum_10_possessions = float(home_success_10 - away_success_10) / max(10, home_total_10 + away_total_10)
                features.away_momentum_10_possessions = float(away_success_10 - home_success_10) / max(10, home_total_10 + away_total_10)
            else:
                features.home_momentum_10_possessions = 0.0
                features.away_momentum_10_possessions = 0.0
        else:
            features.home_momentum_10_possessions = features.home_momentum_5_possessions
            features.away_momentum_10_possessions = away_momentum_5_possessions

    def _calculate_pressure(self, features: BasketballMatchFeatures, set_stats: List[Any]) -> None:
        """Calculate pressure index based on game state."""
        point_diff = features.home_score - features.away_score

        # Pressure increases when game is close
        abs_diff = abs(point_diff)

        if abs_diff <= 2:
            features.home_pressure_index = 1.0
            features.away_pressure_index = 1.0
        elif abs_diff <= 5:
            features.home_pressure_index = 0.7
            features.away_pressure_index = 0.7
        elif abs_diff <= 10:
            features.home_pressure_index = 0.4
            features.away_pressure_index = 0.4
        else:
            features.home_pressure_index = 0.1
            features.away_pressure_index = 0.1

    def _calculate_additional_stats(self, features: BasketballMatchFeatures, set_stats: List[Any]) -> None:
        """Calculate additional stats from set statistics."""
        # Sum across all quarters
        total_home_stats = set_stats[0] if set_stats else type('obj', (), {})()
        total_away_stats = set_stats[1] if len(set_stats) > 1 else type('obj', (), {})()

        # Already calculated in _calculate_shooting_efficiency
        # Can add more aggregation here if needed