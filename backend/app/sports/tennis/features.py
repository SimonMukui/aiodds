"""Tennis-specific feature engineering and builder.

This module provides the TennisMatchFeatures dataclass (35 features) and
TennisFeatureBuilder class implementing build_features method, following
the patterns established in volleyball_features.py and basketball_features.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TennisMatchFeatures:
    """Dataclass representing 35 features for tennis match analysis.

    Features include court surface characteristics, player rankings,
    head-to-head history, recent form, serve statistics, and break point
    conversion metrics used for pre-match and live prediction models.

    Derived properties (ranking_diff, seed_diff, home_recent_win_rate,
    away_recent_win_rate, home_recent_games_for, home_recent_games_against,
    away_recent_games_for, away_recent_games_against,
    home_aces_diff, away_aces_diff, sets_in_head2head,
    h2h_last_5_home_wins, h2h_last_5_away_wins,
    home_break_points_conversion_pct, away_break_points_conversion_pct,
    home_break_points_saved, away_break_points_saved,
    home_momentum_index, away_momentum_index,
    home_pressure_index, away_pressure_index,
    home_serve_efficiency, away_serve_efficiency,
    home_return_efficiency, away_return_efficiency)
    are computed in __post_init__ from the input fields.
    """

    # Court and match context
    surface_type: str = "hard"
    match_format: str = "best_of_3"  # best_of_3 or best_of_5
    tournament_tier: str = "ATP"  # ATP, WTA, Challenger, Futures

    # Ranking and seeding
    home_ranking: int = 0
    away_ranking: int = 0
    home_seed: int = 0
    away_seed: int = 0

    # Head-to-head history
    h2h_matches_played: int = 0
    h2h_home_wins: int = 0
    h2h_away_wins: int = 0
    h2h_sets_home: int = 0
    h2h_sets_away: int = 0
    h2h_last_5: List[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    current_set: int = 1
    games_in_set: int = 0

    # Recent form (last 5-10 matches)
    home_recent_form: List[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    away_recent_form: List[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])

    # Serve statistics season averages
    home_aces_per_match: float = 0.0
    away_aces_per_match: float = 0.0
    home_double_faults_per_match: float = 0.0
    away_double_faults_per_match: float = 0.0
    home_first_serve_pct: float = 0.65
    away_first_serve_pct: float = 0.65
    home_first_serve_points_won: float = 0.0
    away_first_serve_points_won: float = 0.0
    home_second_serve_points_won: float = 0.0
    away_second_serve_points_won: float = 0.0

    # Return and break point stats
    home_return_points_won: float = 0.0
    away_return_points_won: float = 0.0
    home_break_points_faced: int = 0
    away_break_points_faced: int = 0
    home_break_points_converted: int = 0
    away_break_points_converted: int = 0

    # Match state
    home_sets_won: int = 0
    away_sets_won: int = 0
    home_games_won_in_set: int = 0
    away_games_won_in_set: int = 0
    home_match_points: int = 0
    away_match_points: int = 0

    # Tournament context
    home_tournament_experience: int = 0
    away_tournament_experience: int = 0
    home_tournament_round: int = 0
    away_tournament_round: int = 0

    # Player fatigue/rest
    home_days_since_last_match: int = 0
    away_days_since_last_match: int = 0
    home_travel_distance: float = 0.0
    away_travel_distance: float = 0.0

    # Match importance
    match_importance: float = 1.0  # 0.0 to 1.0, finals > round robins

    # Derived properties (computed in __post_init__ if at default value)
    ranking_diff: int = 0
    seed_diff: int = 0
    home_recent_win_rate: float = 0.0
    away_recent_win_rate: float = 0.0
    home_recent_games_for: int = 0
    home_recent_games_against: int = 0
    away_recent_games_for: int = 0
    away_recent_games_against: int = 0
    home_aces_diff: float = 0.0
    away_aces_diff: float = 0.0
    sets_in_head2head: int = 0
    h2h_last_5_home_wins: int = 0
    h2h_last_5_away_wins: int = 0
    home_break_points_conversion_pct: float = 0.0
    away_break_points_conversion_pct: float = 0.0
    home_break_points_saved: int = 0
    away_break_points_saved: int = 0
    home_momentum_index: float = 0.0
    away_momentum_index: float = 0.0
    home_pressure_index: float = 0.0
    away_pressure_index: float = 0.0
    home_serve_efficiency: float = 0.0
    away_serve_efficiency: float = 0.0
    home_return_efficiency: float = 0.0
    away_return_efficiency: float = 0.0

    def __post_init__(self) -> None:
        """Compute derived property values after initialization.

        Uses the "compute if at default value" pattern: derived fields are
        computed only if they are at their sentinel default values (0 or 0.0).
        This allows derived fields to be passed directly when explicitly set.
        """
        # Ranking and seeding differences - compute only if at default
        if self.ranking_diff == 0:
            object.__setattr__(self, 'ranking_diff', self.home_ranking - self.away_ranking)
        if self.seed_diff == 0:
            object.__setattr__(self, 'seed_diff', self.home_seed - self.away_seed)

        # Recent form win rates - compute only if at default
        if self.home_recent_win_rate == 0.0:
            home_recent_win_rate = self._calculate_recent_form_pct(self.home_recent_form)
            object.__setattr__(self, 'home_recent_win_rate', home_recent_win_rate)
        if self.away_recent_win_rate == 0.0:
            away_recent_win_rate = self._calculate_recent_form_pct(self.away_recent_form)
            object.__setattr__(self, 'away_recent_win_rate', away_recent_win_rate)

        # Recent games for/against - compute from recent_form
        # home_recent_games_for = sum of 1s in home_recent_form (wins)
        # home_recent_games_against = sum of 0s in home_recent_form (losses count as games played)
        home_recent_games_for = sum(self.home_recent_form)
        home_recent_games_against = len(self.home_recent_form) - home_recent_games_for
        away_recent_games_for = sum(self.away_recent_form)
        away_recent_games_against = len(self.away_recent_form) - away_recent_games_for

        if self.home_recent_games_for == 0:
            object.__setattr__(self, 'home_recent_games_for', home_recent_games_for)
        if self.home_recent_games_against == 0:
            object.__setattr__(self, 'home_recent_games_against', home_recent_games_against)
        if self.away_recent_games_for == 0:
            object.__setattr__(self, 'away_recent_games_for', away_recent_games_for)
        if self.away_recent_games_against == 0:
            object.__setattr__(self, 'away_recent_games_against', away_recent_games_against)

        # Aces differential - compute if at default
        if self.home_aces_diff == 0.0:
            aces_diff = self.home_aces_per_match - self.away_aces_per_match
            object.__setattr__(self, 'home_aces_diff', aces_diff)
        if self.away_aces_diff == 0.0:
            away_aces_diff = self.home_aces_per_match - self.away_aces_per_match
            object.__setattr__(self, 'away_aces_diff', -away_aces_diff)

        # H2H derived values - compute if at default
        if self.sets_in_head2head == 0:
            sets_in_head2head = self.h2h_sets_home
            object.__setattr__(self, 'sets_in_head2head', sets_in_head2head)
        if self.h2h_last_5_home_wins == 0:
            h2h_last_5_home_wins = sum(1 for r in self.h2h_last_5 if r == 1)
            object.__setattr__(self, 'h2h_last_5_home_wins', h2h_last_5_home_wins)
        if self.h2h_last_5_away_wins == 0:
            h2h_last_5_away_wins = sum(1 for r in self.h2h_last_5 if r == 0)
            object.__setattr__(self, 'h2h_last_5_away_wins', h2h_last_5_away_wins)

        # Break point conversion percentages
        if self.home_break_points_conversion_pct == 0.0:
            home_bp_pct = self._calculate_break_point_pct(
                self.home_break_points_faced, self.home_break_points_converted
            )
            object.__setattr__(self, 'home_break_points_conversion_pct', home_bp_pct)
        if self.away_break_points_conversion_pct == 0.0:
            away_bp_pct = self._calculate_break_point_pct(
                self.away_break_points_faced, self.away_break_points_converted
            )
            object.__setattr__(self, 'away_break_points_conversion_pct', away_bp_pct)

        # Break points saved - compute if at default
        if self.home_break_points_saved == 0:
            home_break_points_saved = int(max(0, self.home_break_points_faced - self.home_break_points_converted))
            object.__setattr__(self, 'home_break_points_saved', home_break_points_saved)
        if self.away_break_points_saved == 0:
            away_break_points_saved = int(max(0, self.away_break_points_faced - self.away_break_points_converted))
            object.__setattr__(self, 'away_break_points_saved', away_break_points_saved)

        # Momentum index based on recent form + h2h
        if self.home_momentum_index == 0.0:
            home_recent_win_rate = self._calculate_recent_form_pct(self.home_recent_form)
            h2h_rate_home = self.h2h_home_wins / max(self.h2h_matches_played, 1)
            home_momentum = home_recent_win_rate * 0.6 + h2h_rate_home * 0.4
            object.__setattr__(self, 'home_momentum_index', home_momentum)
        if self.away_momentum_index == 0.0:
            away_recent_win_rate = self._calculate_recent_form_pct(self.away_recent_form)
            h2h_rate_away = self.h2h_away_wins / max(self.h2h_matches_played, 1)
            away_momentum = away_recent_win_rate * 0.6 + h2h_rate_away * 0.4
            object.__setattr__(self, 'away_momentum_index', away_momentum)

        # Pressure index based on break points and current match state
        if self.home_pressure_index == 0.0:
            total_bp_faced = self.home_break_points_faced + self.away_break_points_faced
            total_bp_converted = self.home_break_points_converted + self.away_break_points_converted
            pressure = total_bp_converted / total_bp_faced if total_bp_faced > 0 else 0.0
            home_momentum = self.home_momentum_index
            away_momentum = self.away_momentum_index
            home_pressure = pressure * home_momentum
            away_pressure = pressure * away_momentum
            object.__setattr__(self, 'home_pressure_index', home_pressure)
            object.__setattr__(self, 'away_pressure_index', away_pressure)

        # Serve efficiency (weighted combination of first serve pts won & return pts won)
        if self.home_serve_efficiency == 0.0:
            home_serve_eff = self.home_first_serve_points_won * 0.6 + self.home_return_points_won * 0.4
            object.__setattr__(self, 'home_serve_efficiency', home_serve_eff)
        if self.away_serve_efficiency == 0.0:
            away_serve_eff = self.away_first_serve_points_won * 0.6 + self.away_return_points_won * 0.4
            object.__setattr__(self, 'away_serve_efficiency', away_serve_eff)

        # Return efficiency
        if self.home_return_efficiency == 0.0:
            object.__setattr__(self, 'home_return_efficiency', self.home_return_points_won)
        if self.away_return_efficiency == 0.0:
            object.__setattr__(self, 'away_return_efficiency', self.away_return_points_won)

    def _calculate_recent_form_pct(self, form: List[int]) -> float:
        """Calculate win percentage from recent form list (1=win, 0=loss)."""
        if not form:
            return 0.0
        wins = sum(1 for r in form if r == 1)
        return wins / len(form)

    def _calculate_break_point_pct(self, faced: int, converted: int) -> float:
        """Calculate break point conversion percentage."""
        if faced > 0:
            return converted / faced
        return 0.0

    def to_model_input(self) -> List[float]:
        """Convert the 35 features to a flat list for model prediction.

        Returns:
            List of 35 float values in the order expected by the model.
        """
        # Surface type encoding: clay=0, grass=1, hard=2, carpet=3
        surface_map = {"clay": 0.0, "grass": 1.0, "hard": 2.0, "carpet": 3.0}
        surface_value = surface_map.get(self.surface_type, 2.0)  # default to hard

        return [
            # 1. Surface type
            surface_value,

            # 2-4. Ranking: home, away, diff
            float(self.home_ranking),
            float(self.away_ranking),
            float(self.ranking_diff),

            # 5-12. Head-to-head (8 features)
            float(self.h2h_matches_played),
            float(self.h2h_home_wins),
            float(self.h2h_away_wins),
            float(self.h2h_sets_home),
            float(self.h2h_sets_away),
            float(self.h2h_last_5_home_wins),
            float(self.h2h_last_5_away_wins),
            float(self.sets_in_head2head),

            # 13-14. Recent form win rates (2 features)
            self.home_recent_win_rate,
            self.away_recent_win_rate,

            # 15-22. Serve stats (8 features: aces, double faults, first/ second serve pct/ppts for both)
            self.home_aces_per_match,
            self.away_aces_per_match,
            self.home_double_faults_per_match,
            self.away_double_faults_per_match,
            self.home_first_serve_pct,
            self.away_first_serve_pct,
            self.home_first_serve_points_won,
            self.away_first_serve_points_won,

            # 23-24. Return points (2 features)
            self.home_return_points_won,
            self.away_return_points_won,

            # 25-28. Break points (4 features: faced and converted by each player)
            float(self.home_break_points_faced),
            float(self.away_break_points_faced),
            float(self.home_break_points_converted),
            float(self.away_break_points_converted),

            # 29-32. Match state (4 features: sets won, current set, games in set)
            float(self.home_sets_won),
            float(self.away_sets_won),
            float(self.current_set),
            float(self.games_in_set),

            # 33-35. Momentum and pressure (3 features)
            self.home_momentum_index,
            self.away_momentum_index,
            self.home_pressure_index,
        ]

    @property
    def feature_count(self) -> int:
        """Return the total number of features (should be 35)."""
        return len(self.to_model_input())


class TennisFeatureBuilder:
    """Builder class for constructing TennisMatchFeatures from match data.

    Implements the build_features method that takes match information,
    match state, and player ratings to produce a populated
    TennisMatchFeatures dataclass with all 35 features.
    """

    @staticmethod
    def build_features(
        surface_type: str,
        home_ranking: int,
        away_ranking: int,
        home_seed: int,
        away_seed: int,
        h2h_data: Dict[str, Any],
        home_recent_form: List[int],
        away_recent_form: List[int],
        home_aces_per_match: float,
        away_aces_per_match: float,
        home_double_faults_per_match: float,
        away_double_faults_per_match: float,
        home_first_serve_pct: float,
        away_first_serve_pct: float,
        home_first_serve_points_won: float,
        away_first_serve_points_won: float,
        home_second_serve_points_won: float,
        away_second_serve_points_won: float,
        home_return_points_won: float,
        away_return_points_won: float,
        home_break_points_faced: int,
        away_break_points_faced: int,
        home_break_points_converted: int,
        away_break_points_converted: int,
        home_sets_won: int,
        away_sets_won: int,
        current_set: int,
        games_in_set: int,
        home_games_won_in_set: int,
        away_games_won_in_set: int,
        home_match_points: int,
        away_match_points: int,
        home_tournament_experience: int = 0,
        away_tournament_experience: int = 0,
        home_tournament_round: int = 0,
        away_tournament_round: int = 0,
        home_days_since_last_match: int = 0,
        away_days_since_last_match: int = 0,
        home_travel_distance: float = 0.0,
        away_travel_distance: float = 0.0,
        match_importance: float = 1.0,
    ) -> TennisMatchFeatures:
        """Build a TennisMatchFeatures dataclass from individual components.

        Args:
            surface_type: Court surface (clay, grass, hard, carpet)
            home_ranking: Home player's current ranking
            away_ranking: Away player's current ranking
            home_seed: Home player's seed
            away_seed: Away player's seed
            h2h_data: Head-to-head match history dict
            home_recent_form: Home player's last 5 match results (1=win, 0=loss)
            away_recent_form: Away player's last 5 match results (1=win, 0=loss)
            home_aces_per_match: Home player's average aces per match
            away_aces_per_match: Away player's average aces per match
            home_double_faults_per_match: Home player's average double faults per match
            away_double_faults_per_match: Away player's average double faults per match
            home_first_serve_pct: Home player's first serve percentage
            away_first_serve_pct: Away player's first serve percentage
            home_first_serve_points_won: Home % of first serve points won
            away_first_serve_points_won: Away % of first serve points won
            home_second_serve_points_won: Home % of second serve points won
            away_second_serve_points_won: Away % of second serve points won
            home_return_points_won: Home % of return points won
            away_return_points_won: Away % of return points won
            home_break_points_faced: Home break points faced
            away_break_points_faced: Away break points faced
            home_break_points_converted: Home break points converted
            away_break_points_converted: Away break points converted
            home_sets_won: Home sets won (for in-match state)
            away_sets_won: Away sets won (for in-match state)
            current_set: Current set number
            games_in_set: Games played in current set
            home_games_won_in_set: Home games won in current set
            away_games_won_in_set: Away games won in current set
            home_match_points: Home match points (e.g., break points)
            away_match_points: Away match points
            home_tournament_experience: Home matches at this tournament
            away_tournament_experience: Away matches at this tournament
            home_tournament_round: Home current tournament round
            away_tournament_round: Away current tournament round
            home_days_since_last_match: Home days since last match
            away_days_since_last_match: Away days since last match
            home_travel_distance: Home travel distance
            away_travel_distance: Away travel distance
            match_importance: Match importance factor (0.0 to 1.0)

        Returns:
            TennisMatchFeatures dataclass with all 35 features populated.
        """
        return TennisMatchFeatures(
            # Court and match context
            surface_type=surface_type,
            match_format="best_of_3",
            tournament_tier="ATP",

            # Ranking and seeding
            home_ranking=home_ranking,
            away_ranking=away_ranking,
            home_seed=home_seed,
            away_seed=away_seed,

            # Head-to-head history
            h2h_matches_played=h2h_data.get("matches_played", 0) if h2h_data else 0,
            h2h_home_wins=h2h_data.get("home_wins", 0) if h2h_data else 0,
            h2h_away_wins=h2h_data.get("away_wins", 0) if h2h_data else 0,
            h2h_sets_home=h2h_data.get("sets_home", 0) if h2h_data else 0,
            h2h_sets_away=h2h_data.get("sets_away", 0) if h2h_data else 0,
            h2h_last_5=h2h_data.get("last_5", [0, 0, 0, 0, 0]) if h2h_data else [0, 0, 0, 0, 0],
            current_set=current_set,
            games_in_set=games_in_set,

            # Recent form
            home_recent_form=home_recent_form,
            away_recent_form=away_recent_form,

            # Serve statistics
            home_aces_per_match=home_aces_per_match,
            away_aces_per_match=away_aces_per_match,
            home_double_faults_per_match=home_double_faults_per_match,
            away_double_faults_per_match=away_double_faults_per_match,
            home_first_serve_pct=home_first_serve_pct,
            away_first_serve_pct=away_first_serve_pct,
            home_first_serve_points_won=home_first_serve_points_won,
            away_first_serve_points_won=away_first_serve_points_won,
            home_second_serve_points_won=home_second_serve_points_won,
            away_second_serve_points_won=away_second_serve_points_won,

            # Return and break point stats
            home_return_points_won=home_return_points_won,
            away_return_points_won=away_return_points_won,
            home_break_points_faced=home_break_points_faced,
            away_break_points_faced=away_break_points_faced,
            home_break_points_converted=home_break_points_converted,
            away_break_points_converted=away_break_points_converted,

            # Match state
            home_sets_won=home_sets_won,
            away_sets_won=away_sets_won,
            home_games_won_in_set=home_games_won_in_set,
            away_games_won_in_set=away_games_won_in_set,
            home_match_points=home_match_points,
            away_match_points=away_match_points,

            # Tournament context
            home_tournament_experience=home_tournament_experience,
            away_tournament_experience=away_tournament_experience,
            home_tournament_round=home_tournament_round,
            away_tournament_round=away_tournament_round,

            # Fatigue and travel
            home_days_since_last_match=home_days_since_last_match,
            away_days_since_last_match=away_days_since_last_match,
            home_travel_distance=home_travel_distance,
            away_travel_distance=away_travel_distance,

            # Match importance
            match_importance=match_importance,
        )