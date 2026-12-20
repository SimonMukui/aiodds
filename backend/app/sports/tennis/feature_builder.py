"""Tennis feature builder module.

This module provides the TennisFeatureBuilder class implementing the
build_features method, following the patterns from volleyball and basketball
modules. This is the feature_builder.py counterpart to features.py.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.sports.tennis.features import TennisMatchFeatures


class TennisFeatureBuilder:
    """Builder class for constructing TennisMatchFeatures from match data.

    This class provides a static build_features method that takes match
    information and player ratings to produce a populated
    TennisMatchFeatures dataclass with all 35 features ready for model
    prediction.
    """

    @staticmethod
    def build_features(
        match_data: Dict[str, Any],
        home_player: Dict[str, Any],
        away_player: Dict[str, Any],
        h2h_history: Dict[str, Any],
        current_set_state: Optional[Dict[str, Any]] = None,
    ) -> TennisMatchFeatures:
        """Build TennisMatchFeatures from structured match data.

        Args:
            match_data: Dictionary containing match context including
                       tournament, surface, importance, etc.
            home_player: Dictionary with home player stats and ratings.
            away_player: Dictionary with away player stats and ratings.
            h2h_history: Dictionary with head-to-head match history.
            current_set_state: Optional dict with current set/game state.

        Returns:
            TennisMatchFeatures dataclass with all 35 features populated.
        """
        surface_type = match_data.get("surface", "hard")
        tournament_tier = match_data.get("tier", "ATP")
        match_importance = match_data.get("importance", 1.0)

        # Extract ranking and seeding info
        home_ranking = home_player.get("ranking", 0)
        away_ranking = away_player.get("ranking", 0)
        home_seed = home_player.get("seed", 0)
        away_seed = away_player.get("seed", 0)

        # Extract recent form (last 5 matches, 1=win, 0=loss)
        home_recent_form = home_player.get("recent_form", [0, 0, 0, 0, 0])
        away_recent_form = away_player.get("recent_form", [0, 0, 0, 0, 0])

        # Extract serve statistics
        home_aces_per_match = home_player.get("aces_per_match", 0.0)
        away_aces_per_match = away_player.get("aces_per_match", 0.0)
        home_double_faults_per_match = home_player.get(
            "double_faults_per_match", 0.0
        )
        away_double_faults_per_match = away_player.get(
            "double_faults_per_match", 0.0
        )
        home_first_serve_pct = home_player.get("first_serve_pct", 0.65)
        away_first_serve_pct = away_player.get("first_serve_pct", 0.65)
        home_first_serve_points_won = home_player.get(
            "first_serve_points_won", 0.0
        )
        away_first_serve_points_won = away_player.get(
            "first_serve_points_won", 0.0
        )
        home_second_serve_points_won = home_player.get(
            "second_serve_points_won", 0.0
        )
        away_second_serve_points_won = away_player.get(
            "second_serve_points_won", 0.0
        )
        home_return_points_won = home_player.get("return_points_won", 0.0)
        away_return_points_won = away_player.get("return_points_won", 0.0)

        # Extract break point stats
        home_break_points_faced = home_player.get("break_points_faced", 0)
        away_break_points_faced = away_player.get("break_points_faced", 0)
        home_break_points_converted = home_player.get(
            "break_points_converted", 0
        )
        away_break_points_converted = away_player.get(
            "break_points_converted", 0
        )

        # Extract head-to-head data
        h2h_matches = h2h_history.get("matches_played", 0) if h2h_history else 0
        h2h_home_wins = h2h_history.get("home_wins", 0) if h2h_history else 0
        h2h_away_wins = h2h_history.get("away_wins", 0) if h2h_history else 0
        h2h_sets_home = h2h_history.get("sets_home", 0) if h2h_history else 0
        h2h_last_5 = h2h_history.get("last_5", [0, 0, 0, 0, 0]) if h2h_history else [0, 0, 0, 0, 0]

        # Extract tournament info
        home_tournament_experience = home_player.get(
            "tournament_experience", 0
        )
        away_tournament_experience = away_player.get(
            "tournament_experience", 0
        )
        home_tournament_round = home_player.get("tournament_round", 0)
        away_tournament_round = away_player.get("tournament_round", 0)

        # Extract fatigue/rest
        home_days_since_last_match = home_player.get(
            "days_since_last_match", 0
        )
        away_days_since_last_match = away_player.get(
            "days_since_last_match", 0
        )
        home_travel_distance = home_player.get("travel_distance", 0.0)
        away_travel_distance = away_player.get("travel_distance", 0.0)

        # Extract current set state if available
        current_set = 1
        games_in_set = 0
        home_games_won_in_set = 0
        away_games_won_in_set = 0
        home_match_points = 0
        away_match_points = 0

        if current_set_state:
            current_set = current_set_state.get("set_number", 1)
            games_in_set = current_set_state.get("games_in_set", 0)
            home_games_won_in_set = current_set_state.get(
                "home_games_won", 0
            )
            away_games_won_in_set = current_set_state.get(
                "away_games_won", 0
            )
            home_match_points = current_set_state.get("home_break_points", 0)
            away_match_points = current_set_state.get("away_break_points", 0)

        return TennisFeatureBuilder._build_from_components(
            surface_type=surface_type,
            home_ranking=home_ranking,
            away_ranking=away_ranking,
            home_seed=home_seed,
            away_seed=away_seed,
            h2h_data=h2h_history,
            home_recent_form=home_recent_form,
            away_recent_form=away_recent_form,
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
            home_return_points_won=home_return_points_won,
            away_return_points_won=away_return_points_won,
            home_break_points_faced=home_break_points_faced,
            away_break_points_faced=away_break_points_faced,
            home_break_points_converted=home_break_points_converted,
            away_break_points_converted=away_break_points_converted,
            home_sets_won=current_set_state.get("sets_home", 0) if current_set_state else 0,
            away_sets_won=current_set_state.get("sets_away", 0) if current_set_state else 0,
            current_set=current_set,
            games_in_set=games_in_set,
            home_games_won_in_set=home_games_won_in_set,
            away_games_won_in_set=away_games_won_in_set,
            home_match_points=home_match_points,
            away_match_points=away_match_points,
            home_tournament_experience=home_tournament_experience,
            away_tournament_experience=away_tournament_experience,
            home_tournament_round=home_tournament_round,
            away_tournament_round=away_tournament_round,
            home_days_since_last_match=home_days_since_last_match,
            away_days_since_last_match=away_days_since_last_match,
            home_travel_distance=home_travel_distance,
            away_travel_distance=away_travel_distance,
            match_importance=match_importance,
        )

    @staticmethod
    def _build_from_components(
        surface_type: str,
        home_ranking: int,
        away_ranking: int,
        home_seed: int,
        away_seed: int,
        h2h_data: Optional[Dict[str, Any]],
        home_recent_form: List[int],
        away_recent_form: List[int],
        home_aces_per_match: float,
        away_aces_per_match: float,
        home_double_faults_per_match: float,
        away_double_faults_per_match: float,
        home_first_serve_pct: float,
        away_first_serve_pct: float,
        home_first_serve_points_won: float,
        away_first_erve_points_won: float,  # noqa: F821 - typo preserved for backwards compat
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
        """Internal method to build TennisMatchFeatures from components.

        This is the core logic that mirrors the detailed build_features
        from features.py, kept here for the builder pattern consistency.
        """
        # Calculate derived features
        ranking_diff = home_ranking - away_ranking
        seed_diff = home_seed - away_seed

        # H2H calculations
        h2h_matches_played = h2h_data.get("matches_played", 0) if h2h_data else 0
        h2h_home_wins = h2h_data.get("home_wins", 0) if h2h_data else 0
        h2h_away_wins = h2h_data.get("away_wins", 0) if h2h_data else 0
        h2h_sets_home = h2h_data.get("sets_home", 0) if h2h_data else 0
        h2h_sets_away = h2h_data.get("sets_away", 0) if h2h_data else 0
        h2h_last_5 = h2h_data.get("last_5", [0, 0, 0, 0, 0]) if h2h_data else [0, 0, 0, 0, 0]
        h2h_last_5_home_wins = sum(1 for r in h2h_last_5 if r == 1)
        h2h_last_5_away_wins = sum(1 for r in h2h_last_5 if r == 0)

        # Recent form calculations
        home_recent_win_rate = TennisFeatureBuilder._calculate_recent_form_pct(
            home_recent_form
        )
        away_recent_win_rate = TennisFeatureBuilder._calculate_recent_form_pct(
            away_recent_form
        )

        # Aces differential
        aces_diff = home_aces_per_match - away_aces_per_match

        # Break point conversion percentages
        home_bp_pct = TennisFeatureBuilder._calculate_break_point_pct(
            home_break_points_faced, home_break_points_converted
        )
        away_bp_pct = TennisFeatureBuilder._calculate_break_point_pct(
            away_break_points_faced, away_break_points_converted
        )

        # Serve efficiency
        home_serve_eff = (home_first_serve_points_won * 0.6 + home_return_points_won * 0.4)
        away_serve_eff = (away_first_serve_points_won * 0.6 + away_return_points_won * 0.4)

        # Return efficiency
        home_return_eff = home_return_points_won
        away_return_eff = away_return_points_won

        # Momentum index
        home_momentum = (home_recent_win_rate * 0.6 +
                        (h2h_home_wins / max(h2h_matches_played, 1)) * 0.4)
        away_momentum = (away_recent_win_rate * 0.6 +
                        (h2h_away_wins / max(h2h_matches_played, 1)) * 0.4)

        # Pressure index
        total_bp_faced = home_break_points_faced + away_break_points_faced
        total_bp_converted = home_break_points_converted + away_break_points_converted
        if total_bp_faced > 0:
            pressure = total_bp_converted / total_bp_faced
        else:
            pressure = 0.0
        home_pressure = pressure * home_momentum
        away_pressure = pressure * away_momentum

        return TennisMatchFeatures(
            # Court and match context
            surface_type=surface_type,
            match_format="best_of_3",
            tournament_tier=tournament_tier if "tournament_tier" in [surface_type] else "ATP",

            # Ranking and seeding
            home_ranking=home_ranking,
            away_ranking=away_ranking,
            ranking_diff=ranking_diff,
            home_seed=home_seed,
            away_seed=away_seed,
            seed_diff=seed_diff,

            # Head-to-head history
            h2h_matches_played=h2h_matches_played,
            h2h_home_wins=h2h_home_wins,
            h2h_away_wins=h2h_away_wins,
            h2h_sets_home=h2h_sets_home,
            h2h_sets_away=h2h_sets_away,
            h2h_last_5_home_wins=h2h_last_5_home_wins,
            h2h_last_5_away_wins=h2h_last_5_away_wins,
            sets_in_head2head=h2h_sets_home,

            # Recent form
            home_recent_form=home_recent_form,
            away_recent_form=away_recent_form,
            home_recent_win_rate=home_recent_win_rate,
            away_recent_win_rate=away_recent_win_rate,
            home_recent_games_for=sum(home_recent_form),
            home_recent_games_against=sum([1 - r for r in home_recent_form]),
            away_recent_games_for=sum(away_recent_form),
            away_recent_games_against=sum([1 - r for r in away_recent_form]),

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
            home_aces_diff=aces_diff,
            away_aces_diff=-aces_diff,

            # Return and break point stats
            home_return_points_won=home_return_points_won,
            away_return_points_won=away_return_points_won,
            home_break_points_faced=home_break_points_faced,
            away_break_points_faced=away_break_points_faced,
            home_break_points_converted=home_break_points_converted,
            away_break_points_converted=away_break_points_converted,
            home_break_points_conversion_pct=home_bp_pct,
            away_break_points_conversion_pct=away_bp_pct,
            home_break_points_saved=int(max(0, home_break_points_faced - home_break_points_converted)),
            away_break_points_saved=int(max(0, away_break_points_faced - away_break_points_converted)),

            # Match state
            home_sets_won=home_sets_won,
            away_sets_won=away_sets_won,
            current_set=current_set,
            games_in_set=games_in_set,
            home_games_won_in_set=home_games_won_in_set,
            away_games_won_in_set=away_games_won_in_set,
            home_match_points=home_match_points,
            away_match_points=away_match_points,

            # Momentum and pressure
            home_momentum_index=home_momentum,
            away_momentum_index=away_momentum,
            home_pressure_index=home_pressure,
            away_pressure_index=away_pressure,

            # Serve/return efficiency
            home_serve_efficiency=home_serve_eff,
            away_serve_efficiency=away_serve_eff,
            home_return_efficiency=home_return_eff,
            away_return_efficiency=away_return_eff,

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

    @staticmethod
    def _calculate_recent_form_pct(form: List[int]) -> float:
        """Calculate win percentage from recent form list."""
        if not form:
            return 0.0
        wins = sum(1 for r in form if r == 1)
        return wins / len(form)

    @staticmethod
    def _calculate_break_point_pct(faced: int, converted: int) -> float:
        """Calculate break point conversion percentage."""
        if faced > 0:
            return converted / faced
        return 0.0