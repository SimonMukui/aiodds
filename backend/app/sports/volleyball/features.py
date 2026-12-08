"""Volleyball feature engineering for live probability models."""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.models import Match, VolleyballMatchState, VolleyballSetStats, VolleyballTeamRating


@dataclass
class VolleyballMatchFeatures:
    """Feature vector for volleyball match probability prediction."""

    # Match context
    match_id: UUID
    home_team_id: UUID
    away_team_id: UUID
    sport: str = "volleyball"
    competition_level: float = 1.0  # Normalized competition strength

    # Pre-match team strength ratings
    home_team_rating_overall: float = 1500.0
    away_team_rating_overall: float = 1500.0
    rating_diff_overall: float = 0.0

    # Additional team ratings
    home_attack_rating: float = 1500.0
    away_attack_rating: float = 1500.0
    home_serve_rating: float = 1500.0
    away_serve_rating: float = 1500.0
    home_block_rating: float = 1500.0
    away_block_rating: float = 1500.0
    home_reception_rating: float = 1500.0
    away_reception_rating: float = 1500.0
    home_defense_rating: float = 1500.0
    away_defense_rating: float = 1500.0
    form_diff: float = 0.0
    home_first_set_rating: float = 1500.0
    away_first_set_rating: float = 1500.0
    home_deciding_set_rating: float = 1500.0
    away_deciding_set_rating: float = 1500.0
    home_court_advantage: float = 5.0  # points per set

    # Home/away advantage calculated from ratings
    # Already computed as home - away

    # Current match state
    current_set: int = 1
    sets_to_win: int = 3
    max_sets: int = 5
    sets_remaining: int = 3
    home_sets_won: int = 0
    away_sets_won: int = 0
    home_points: int = 0
    away_points: int = 0
    point_diff: int = 0
    is_deciding_set: bool = False

    # Serving information
    home_team_serving: bool = True
    serve_streak: int = 0
    home_serve_pct: float = 0.5
    away_serve_pct: float = 0.5

    # Set points
    is_set_point: bool = False
    is_match_point: bool = False
    points_to_set_win_home: int = 25
    points_to_set_win_away: int = 25

    # Rotation advantages
    home_rotation_advantage: float = 0.0
    away_rotation_advantage: float = 0.0

    # Momentum indicators
    momentum_3_rally: float = 0.0
    momentum_5_rally: float = 0.0
    momentum_10_rally: float = 0.0

    # Pressure and timing
    pressure_index: float = 0.0

    # Set progression
    set_progress: float = 0.0

    # Time
    time_elapsed_minutes: float = 0.0

    # Data quality
    events_analyzed: int = 0
    data_completeness: float = 1.0

    # Additional stats for model input
    home_attack_efficiency: float = 0.0
    away_attack_efficiency: float = 0.0
    home_serve_efficiency: float = 0.0
    away_serve_efficiency: float = 0.0
    home_reception_quality: float = 0.0
    away_reception_quality: float = 0.0
    home_block_rate: float = 0.0
    away_block_rate: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert features to dictionary."""
        return {
            "match_id": str(self.match_id),
            "home_team_id": str(self.home_team_id),
            "away_team_id": str(self.away_team_id),
            "home_team_rating_overall": self.home_team_rating_overall,
            "away_team_rating_overall": self.away_team_rating_overall,
            "rating_diff_overall": self.rating_diff_overall,
            "home_sets_won": self.home_sets_won,
            "away_sets_won": self.away_sets_won,
            "sets_remaining": self.sets_remaining,
            "current_set": self.current_set,
            "home_points": self.home_points,
            "away_points": self.away_points,
            "point_diff": self.point_diff,
            "home_team_serving": self.home_team_serving,
            "serve_streak": self.serve_streak,
            "is_set_point": self.is_set_point,
            "is_match_point": self.is_match_point,
            "points_to_set_win_home": self.points_to_set_win_home,
            "points_to_set_win_away": self.points_to_set_win_away,
            "home_rotation_advantage": self.home_rotation_advantage,
            "away_rotation_advantage": self.away_rotation_advantage,
            "momentum_3_rally": self.momentum_3_rally,
            "momentum_5_rally": self.momentum_5_rally,
            "momentum_10_rally": self.momentum_10_rally,
            "pressure_index": self.pressure_index,
            "is_deciding_set": self.is_deciding_set,
            "set_progress": self.set_progress,
            "time_elapsed_minutes": self.time_elapsed_minutes,
            "events_analyzed": self.events_analyzed,
            "data_completeness": self.data_completeness,
            "home_attack_efficiency": self.home_attack_efficiency,
            "away_attack_efficiency": self.away_attack_efficiency,
            "home_serve_efficiency": self.home_serve_efficiency,
            "away_serve_efficiency": self.away_serve_efficiency,
            "home_reception_quality": self.home_reception_quality,
            "away_reception_quality": self.away_reception_quality,
            "home_block_rate": self.home_block_rate,
            "away_block_rate": self.away_block_rate,
            "home_serve_pct": self.home_serve_pct,
            "away_serve_pct": self.away_serve_pct,
            "home_attack_rating": self.home_attack_rating,
            "away_attack_rating": self.away_attack_rating,
            "home_serve_rating": self.home_serve_rating,
            "away_serve_rating": self.away_serve_rating,
            "home_block_rating": self.home_block_rating,
            "away_block_rating": self.away_block_rating,
            "home_reception_rating": self.home_reception_rating,
            "away_reception_rating": self.away_reception_rating,
            "home_defense_rating": self.home_defense_rating,
            "away_defense_rating": self.away_defense_rating,
            "home_court_advantage": self.home_court_advantage,
            "form_diff": self.form_diff,
            "home_first_set_rating": self.home_first_set_rating,
            "away_first_set_rating": self.away_first_set_rating,
            "home_deciding_set_rating": self.home_deciding_set_rating,
            "away_deciding_set_rating": self.away_deciding_set_rating,
            "competition_level": self.competition_level,
        }

    def to_model_input(self) -> List[float]:
        """Convert features to a flat list for model input.

        Returns 43 features for the volleyball prediction model.
        """
        return [
            # Match context
            float(self.current_set),
            float(self.sets_to_win),
            float(self.max_sets),
            float(self.home_sets_won),
            float(self.away_sets_won),
            float(self.sets_remaining),
            float(self.home_points),
            float(self.away_points),
            float(self.point_diff),
            int(self.home_team_serving),
            float(self.serve_streak),
            float(self.set_progress),
            float(self.time_elapsed_minutes),

            # Rating features
            float(self.home_team_rating_overall),
            float(self.away_team_rating_overall),
            float(self.rating_diff_overall),
            float(self.home_attack_rating),
            float(self.away_attack_rating),
            float(self.home_serve_rating),
            float(self.away_serve_rating),
            float(self.home_block_rating),
            float(self.away_block_rating),
            float(self.home_reception_rating),
            float(self.away_reception_rating),
            float(self.home_defense_rating),
            float(self.away_defense_rating),
            float(self.form_diff),
            float(self.home_first_set_rating),
            float(self.away_first_set_rating),
            float(self.home_deciding_set_rating),
            float(self.away_deciding_set_rating),
            float(self.home_court_advantage),

            # Pressure and set points
            float(self.is_set_point),
            float(self.is_match_point),
            float(self.is_deciding_set),
            float(self.points_to_set_win_home),
            float(self.points_to_set_win_away),
            self.pressure_index,

            # Rotation advantages
            self.home_rotation_advantage,
            self.away_rotation_advantage,

            # Momentum indicators
            self.momentum_3_rally,
            self.momentum_5_rally,
            self.momentum_10_rally,

            # Efficiency metrics
            self.home_attack_efficiency,
            self.away_attack_efficiency,
            self.home_serve_efficiency,
            self.away_serve_efficiency,
            self.home_reception_quality,
            self.away_reception_quality,
            self.home_block_rate,
            self.away_block_rate,

            # Serve percentage metrics
            self.home_serve_pct,
            self.away_serve_pct,

            # Data quality
            float(self.events_analyzed),
            self.data_completeness,
            self.competition_level,
        ]


class VolleyballFeatureBuilder:
    """Builds feature vectors from volleyball match state."""

    def __init__(self):
        pass

    def build_features(
        self,
        match: Match,
        match_state: VolleyballMatchState,
        set_stats: Optional[List[VolleyballSetStats]] = None,
        home_rating: Optional[VolleyballTeamRating] = None,
        away_rating: Optional[VolleyballTeamRating] = None,
        recent_events: Optional[List[Any]] = None,
        match_start_time: Optional[datetime] = None,
    ) -> VolleyballMatchFeatures:
        """Build complete feature vector for a match.

        Args:
            match: The match model
            match_state: Current volleyball match state
            set_stats: Optional list of set statistics
            home_rating: Optional home team rating
            away_rating: Optional away team rating
            recent_events: Optional recent events for momentum calculation
            match_start_time: Optional match start time

        Returns:
            VolleyballMatchFeatures with all computed features
        """
        from app.models.volleyball import VolleyballSetStats, VolleyballTeamRating

        features = VolleyballMatchFeatures(
            match_id=match.id,
            home_team_id=match.home_team_id,
            away_team_id=match.away_team_id,
        )

        # Team ratings
        if home_rating:
            features.home_team_rating_overall = home_rating.overall_rating
            features.home_attack_rating = home_rating.attack_rating
            features.home_serve_rating = home_rating.serve_rating
            features.home_block_rating = home_rating.block_rating
            features.home_reception_rating = home_rating.reception_rating
            features.home_defense_rating = home_rating.defense_rating
            features.home_first_set_rating = home_rating.first_set_rating
            features.home_deciding_set_rating = home_rating.deciding_set_rating
            features.form_diff = home_rating.form_rating - (away_rating.form_rating if away_rating else 1500.0)

            # Calculate home court advantage from ratings
            features.home_court_advantage = home_rating.home_rating - (away_rating.away_rating if away_rating else 1500.0)

            # Rotation advantage
            if home_rating.rotation_ratings and match_state.home_rotation:
                rot_rating = home_rating.rotation_ratings.get(str(match_state.home_rotation), 1500.0)
                features.home_rotation_advantage = (rot_rating - home_rating.overall_rating) / 100.0

        if away_rating:
            features.away_team_rating_overall = away_rating.overall_rating
            features.away_attack_rating = away_rating.attack_rating
            features.away_serve_rating = away_rating.serve_rating
            features.away_block_rating = away_rating.block_rating
            features.away_reception_rating = away_rating.reception_rating
            features.away_defense_rating = away_rating.defense_rating
            features.away_first_set_rating = away_rating.first_set_rating
            features.away_deciding_set_rating = away_rating.deciding_set_rating

            # Rotation advantage
            if away_rating.rotation_ratings and match_state.away_rotation:
                rot_rating = away_rating.rotation_ratings.get(str(match_state.away_rotation), 1500.0)
                features.away_rotation_advantage = (rot_rating - away_rating.overall_rating) / 100.0

        # Rating difference
        features.rating_diff_overall = features.home_team_rating_overall - features.away_team_rating_overall

        # Current match state
        features.current_set = match_state.current_set
        features.sets_to_win = match_state.sets_to_win
        features.max_sets = match_state.max_sets
        features.home_sets_won = match_state.home_sets_won or 0
        features.away_sets_won = match_state.away_sets_won or 0

        # Sets remaining
        home_sets_to_win = features.sets_to_win
        away_sets_to_win = features.sets_to_win
        sets_needed_home = max(0, home_sets_to_win - features.home_sets_won)
        sets_needed_away = max(0, away_sets_to_win - features.away_sets_won)
        features.sets_remaining = min(sets_needed_home, sets_needed_away)

        # Current set points
        features.home_points = match_state.home_points
        features.away_points = match_state.away_points
        features.point_diff = features.home_points - features.away_points

        # Deciding set check
        is_fifth_set = features.max_sets == 5 and features.current_set == 5
        features.is_deciding_set = is_fifth_set

        # Points to set win (25 for regular, 15 for deciding)
        if is_fifth_set:
            points_to_win = match_state.deciding_set_points or 15
        else:
            points_to_win = match_state.regular_set_points or 25
        features.points_to_set_win_home = points_to_win - features.home_points
        features.points_to_set_win_away = points_to_win - features.away_points

        # Serving information
        features.home_team_serving = (
            match_state.serving_team_id is not None and
            match_state.serving_team_id == match.home_team_id
        )
        features.serve_streak = match_state.serve_count or 0

        # Set progress
        total_points = features.home_points + features.away_points
        features.set_progress = min(1.0, total_points / points_to_win)

        # Calculate serve percentage based on set statistics
        if set_stats:
            home_serves = sum(
                s.serves_total for s in set_stats
                if s.team_id == match.home_team_id
            )
            away_serves = sum(
                s.serves_total for s in set_stats
                if s.team_id == match.away_team_id
            )
            home_aces = sum(
                s.serves_aces for s in set_stats
                if s.team_id == match.home_team_id
            )
            away_aces = sum(
                s.serves_aces for s in set_stats
                if s.team_id == match.away_team_id
            )

            # Serve percentage: aces + unforced errors / total serves
            # Higher percentage = better serving performance
            if home_serves > 0:
                home_errors = sum(
                    s.serves_errors for s in set_stats
                    if s.team_id == match.home_team_id
                )
                features.home_serve_pct = (home_aces + home_serves - home_errors) / (home_serves * 2)
                features.home_serve_pct = max(0.0, min(1.0, features.home_serve_pct))
            if away_serves > 0:
                away_errors = sum(
                    s.serves_errors for s in set_stats
                    if s.team_id == match.away_team_id
                )
                features.away_serve_pct = (away_aces + away_serves - away_errors) / (away_serves * 2)
                features.away_serve_pct = max(0.0, min(1.0, features.away_serve_pct))

        # Pressure calculations
        self._calculate_pressure(features)

        # Is set point detection
        points_to_win_check = match_state.deciding_set_points if is_fifth_set else match_state.regular_set_points
        features.is_set_point = (
            features.home_points >= points_to_win - 1 or
            features.away_points >= points_to_win - 1
        )

        # Is match point detection
        features.is_match_point = (
            features.is_set_point and
            (features.home_sets_won == features.sets_to_win - 1 or
             features.away_sets_won == features.sets_to_win - 1)
        )

        # Momentum calculation from set stats
        self._calculate_momentum(features, set_stats)

        # Time elapsed
        if match_start_time:
            features.time_elapsed_minutes = (datetime.utcnow() - match_start_time).total_seconds() / 60.0

        # Data quality
        features.events_analyzed = len(recent_events) if recent_events else 0
        features.data_completeness = min(1.0, features.events_analyzed / 50.0) if features.events_analyzed > 0 else 0.5

        # Additional stats from set_stats
        if set_stats:
            self._calculate_set_stats(features, set_stats, match_state.current_set)

        return features

    def _calculate_pressure(self, features: VolleyballMatchFeatures) -> None:
        """Calculate pressure index based on set score."""
        # High pressure when tied or close in deciding set
        if features.is_deciding_set:
            if abs(features.home_points - features.away_points) <= 2:
                features.pressure_index = 1.0
            elif abs(features.home_points - features.away_points) <= 5:
                features.pressure_index = 0.7
            else:
                features.pressure_index = 0.3
        else:
            if abs(features.home_points - features.away_points) <= 1:
                features.pressure_index = 0.5
            else:
                features.pressure_index = 0.3

    def _calculate_momentum(
        self,
        features: VolleyballMatchFeatures,
        set_stats: Optional[List[VolleyballSetStats]]
    ) -> None:
        """Calculate momentum indicators from recent set stats."""
        if not set_stats:
            return

        # Calculate momentum from recent rallies in current set
        current_home_stats = next(
            (s for s in set_stats if s.set_number == features.current_set and s.team_id == features.home_team_id),
            None
        )
        current_away_stats = next(
            (s for s in set_stats if s.set_number == features.current_set and s.team_id == features.away_team_id),
            None
        )

        if current_home_stats and current_away_stats:
            # Calculate rally momentum from attacks and digs
            home_total = current_home_stats.attacks_total + current_home_stats.receptions_total
            away_total = current_away_stats.attacks_total + current_away_stats.receptions_total

            if home_total > 0 and away_total > 0:
                # Use kills/digs as proxy for rally momentum
                home_success = current_home_stats.attacks_kills + current_home_stats.receptions_good + current_home_stats.blocks_kills
                away_success = current_away_stats.attacks_kills + current_away_stats.receptions_good + current_away_stats.blocks_kills

                features.momentum_3_rally = float(home_success - away_success) / max(3, home_total + away_total)
                features.momentum_5_rally = float(home_success - away_success) / max(5, home_total + away_total)
                features.momentum_10_rally = float(home_success - away_success) / max(10, home_total + away_total)

    def _calculate_set_stats(
        self,
        features: VolleyballMatchFeatures,
        set_stats: List[VolleyballSetStats],
        current_set: int
    ) -> None:
        """Calculate additional stats from set statistics."""
        # Filter stats for current set
        current_stats = [s for s in set_stats if s.set_number == current_set]

        if not current_stats:
            return

        # Home team stats
        home_stats = next((s for s in current_stats if s.team_id == features.home_team_id), None)
        away_stats = next((s for s in current_stats if s.team_id == features.away_team_id), None)

        if home_stats:
            # Attack efficiency
            if home_stats.attacks_total > 0:
                features.home_attack_efficiency = (
                    home_stats.attacks_kills - home_stats.attacks_errors - home_stats.attacks_blocked
                ) / home_stats.attacks_total

            # Serve efficiency
            if home_stats.serves_total > 0:
                features.home_serve_efficiency = (
                    home_stats.serves_aces - home_stats.serves_errors
                ) / home_stats.serves_total

            # Reception quality
            if home_stats.receptions_total > 0:
                features.home_reception_quality = (
                    home_stats.receptions_perfect + home_stats.receptions_good
                ) / home_stats.receptions_total

            # Block rate
            if home_stats.attacks_total > 0:
                features.home_block_rate = home_stats.blocks_kills / home_stats.attacks_total

        if away_stats:
            # Attack efficiency
            if away_stats.attacks_total > 0:
                features.away_attack_efficiency = (
                    away_stats.attacks_kills - away_stats.attacks_errors - away_stats.attacks_blocked
                ) / away_stats.attacks_total

            # Serve efficiency
            if away_stats.serves_total > 0:
                features.away_serve_efficiency = (
                    away_stats.serves_aces - away_stats.serves_errors
                ) / away_stats.serves_total

            # Reception quality
            if away_stats.receptions_total > 0:
                features.away_reception_quality = (
                    away_stats.receptions_perfect + away_stats.receptions_good
                ) / away_stats.receptions_total

            # Block rate
            if away_stats.attacks_total > 0:
                features.away_block_rate = away_stats.blocks_kills / away_stats.attacks_total