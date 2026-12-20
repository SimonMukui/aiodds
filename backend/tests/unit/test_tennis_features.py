"""Comprehensive tests for tennis feature engineering.

Following the same pytest patterns used in test_volleyball_features.py.
Tests cover TennisMatchFeatures dataclass, TennisFeatureBuilder.build_features,
and feature validation.
"""

from __future__ import annotations

import pytest

from app.sports.tennis.features import (
    TennisMatchFeatures,
    TennisFeatureBuilder,
)
from app.sports.tennis.models import TennisMatchState, TennisPlayerRating, CourtSurface


class TestTennisMatchFeatures:
    """Tests for TennisMatchFeatures dataclass."""

    def test_default_values(self) -> None:
        """Test that features default to expected values."""
        features = TennisMatchFeatures()
        assert features.surface_type == "hard"
        assert features.match_format == "best_of_3"
        assert features.tournament_tier == "ATP"
        assert features.ranking_diff == 0
        assert features.seed_diff == 0
        assert features.h2h_matches_played == 0
        assert features.sets_in_head2head == 0
        assert features.home_recent_win_rate == 0.0
        assert features.away_recent_win_rate == 0.0
        assert features.match_importance == 1.0

    def test_custom_values(self) -> None:
        """Test feature creation with custom values."""
        features = TennisMatchFeatures(
            surface_type="clay",
            ranking_diff=50,
            h2h_matches_played=10,
            h2h_home_wins=6,
            h2h_away_wins=4,
            sets_in_head2head=3,
            home_recent_form=[1, 0, 1, 1, 0],
            away_recent_form=[0, 1, 0, 1, 1],
            home_aces_per_match=5.0,
            away_aces_per_match=3.0,
            home_double_faults_per_match=2.0,
            away_double_faults_per_match=1.5,
            home_first_serve_pct=0.68,
            away_first_serve_pct=0.62,
            home_first_serve_points_won=0.72,
            away_first_serve_points_won=0.65,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.40,
            home_return_points_won=0.42,
            away_return_points_won=0.38,
            home_break_points_faced=15,
            away_break_points_faced=12,
            home_break_points_converted=4,
            away_break_points_converted=3,
            home_sets_won=2,
            away_sets_won=1,
            current_set=3,
            home_games_won_in_set=4,
            away_games_won_in_set=2,
            home_match_points=2,
            away_match_points=1,
            match_importance=0.9,
        )
        assert features.surface_type == "clay"
        assert features.ranking_diff == 50
        assert features.h2h_matches_played == 10
        assert features.h2h_home_wins == 6
        assert features.h2h_away_wins == 4
        assert features.sets_in_head2head == 3
        assert features.home_recent_win_rate == 0.6  # 3 wins / 5 matches
        assert features.away_recent_win_rate == 0.6  # 3 wins / 5 matches
        assert features.home_aces_per_match == 5.0
        assert features.away_aces_per_match == 3.0
        assert features.match_importance == 0.9

        # Added missing variable access - the above line 80 had feature instead of features
        assert features.home_aces_per_match == 5.0

    def test_ranking_diff_calculation(self) -> None:
        """Test ranking_diff is home_ranking - away_ranking."""
        features = TennisMatchFeatures(
            home_ranking=10,
            away_ranking=5,
        )
        assert features.ranking_diff == 5

    def test_feature_count_via_model_input(self) -> None:
        """Test that to_model_input returns 35 features."""
        features = TennisMatchFeatures()
        model_input = features.to_model_input()
        assert len(model_input) == 35, (
            f"Expected 35 features, got {len(model_input)}"
        )

    def test_to_model_input_order(self) -> None:
        """Test that to_model_input returns features in correct order."""
        features = TennisMatchFeatures(
            surface_type="hard",
            home_ranking=1,
            away_ranking=2,
            ranking_diff=-1,
            home_seed=1,
            away_seed=2,
            seed_diff=-1,
            h2h_matches_played=0,
            h2h_home_wins=0,
            h2h_away_wins=0,
            h2h_sets_home=0,
            h2h_sets_away=0,
            h2h_last_5_home_wins=0,
            h2h_last_5_away_wins=0,
            sets_in_head2head=0,
            home_recent_win_rate=0.0,
            away_recent_win_rate=0.0,
            home_aces_per_match=0.0,
            away_aces_per_match=0.0,
            home_double_faults_per_match=0.0,
            away_double_faults_per_match=0.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.65,
            home_first_serve_points_won=0.0,
            away_first_serve_points_won=0.0,
            home_second_serve_points_won=0.0,
            away_second_serve_points_won=0.0,
            home_aces_diff=0.0,
            away_aces_diff=0.0,
            home_return_points_won=0.0,
            away_return_points_won=0.0,
            home_break_points_faced=0,
            away_break_points_faced=0,
            home_break_points_converted=0,
            away_break_points_converted=0,
            home_break_points_conversion_pct=0.0,
            away_break_points_conversion_pct=0.0,
            home_break_points_saved=0,
            away_break_points_saved=0,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
            home_momentum_index=0.0,
            away_momentum_index=0.0,
            home_pressure_index=0.0,
            away_pressure_index=0.0,
            home_serve_efficiency=0.0,
            away_serve_efficiency=0.0,
            home_return_efficiency=0.0,
            away_return_efficiency=0.0,
            home_tournament_experience=0,
            away_tournament_experience=0,
            home_tournament_round=0,
            away_tournament_round=0,
            home_days_since_last_match=0,
            away_days_since_last_match=0,
            home_travel_distance=0.0,
            away_travel_distance=0.0,
            match_importance=1.0,
        )
        model_input = features.to_model_input()
        assert len(model_input) == 35

    def test_surface_type_validation(self) -> None:
        """Test surface_type accepts valid values."""
        for surface in ["clay", "grass", "hard", "carpet"]:
            features = TennisMatchFeatures(surface_type=surface)
            assert features.surface_type == surface

    def test_recent_form_win_rate(self) -> None:
        """Test recent form win rate calculation."""
        # 3 wins, 2 losses
        features = TennisMatchFeatures(
            home_recent_form=[1, 0, 1, 1, 0],
            away_recent_form=[0, 0, 1, 0, 1],
        )
        assert features.home_recent_win_rate == 0.6  # 3/5
        assert features.away_recent_win_rate == 0.4  # 2/5

    def test_aces_diff_calculation(self) -> None:
        """Test aces_diff is home_aces - away_aces."""
        features = TennisMatchFeatures(
            home_aces_per_match=7.5,
            away_aces_per_match=4.2,
        )
        assert features.home_aces_diff == 3.3  # 7.5 - 4.2
        assert features.away_aces_diff == -3.3  # 4.2 - 7.5


class TestTennisFeatureBuilder:
    """Tests for TennisFeatureBuilder.build_features method."""

    def test_build_features_minimal(self) -> None:
        """Test building features with minimal required data."""
        features = TennisFeatureBuilder.build_features(
            surface_type="hard",
            home_ranking=10,
            away_ranking=5,
            home_seed=1,
            away_seed=2,
            h2h_data={"matches_played": 3, "home_wins": 2, "away_wins": 1,
                     "sets_home": 3, "sets_away": 1, "last_5": [1, 0, 1]},
            home_recent_form=[1, 0, 1, 0, 1],
            away_recent_form=[0, 1, 0, 1, 0],
            home_aces_per_match=5.0,
            away_aces_per_match=3.0,
            home_double_faults_per_match=1.0,
            away_double_faults_per_match=2.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.60,
            home_first_serve_points_won=0.70,
            away_first_serve_points_won=0.62,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.40,
            home_return_points_won=0.42,
            away_return_points_won=0.38,
            home_break_points_faced=10,
            away_break_points_faced=8,
            home_break_points_converted=3,
            away_break_points_converted=2,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
        )
        assert features is not None
        assert features.surface_type == "hard"
        assert features.ranking_diff == 5  # 10 - 5
        assert features.seed_diff == -1  # 1 - 2
        assert features.h2h_matches_played == 3
        assert features.h2h_home_wins == 2
        assert features.h2h_away_wins == 1
        assert features.sets_in_head2head == 3
        assert features.home_recent_win_rate == 0.6  # 3/5
        assert features.away_recent_win_rate == 0.4  # 2/5
        assert features.home_aces_per_match == 5.0
        assert features.away_aces_per_match == 3.0
        assert features.home_aces_diff == 2.0  # 5.0 - 3.0
        assert features.away_aces_diff == -2.0  # 3.0 - 5.0
        assert features.match_importance == 1.0  # default

    def test_build_features_with_tournament_context(self) -> None:
        """Test building features with full tournament context."""
        features = TennisFeatureBuilder.build_features(
            surface_type="clay",
            home_ranking=5,
            away_ranking=8,
            home_seed=2,
            away_seed=3,
            h2h_data={"matches_played": 8, "home_wins": 5, "away_wins": 3,
                     "sets_home": 12, "sets_away": 8, "last_5": [1, 1, 0, 1, 0]},
            home_recent_form=[1, 1, 0, 1, 0],
            away_recent_form=[0, 1, 1, 0, 1],
            home_aces_per_match=4.5,
            away_aces_per_match=3.8,
            home_double_faults_per_match=1.2,
            away_double_faults_per_match=1.5,
            home_first_serve_pct=0.68,
            away_first_serve_pct=0.64,
            home_first_serve_points_won=0.72,
            away_first_serve_points_won=0.66,
            home_second_serve_points_won=0.48,
            away_second_serve_points_won=0.44,
            home_return_points_won=0.45,
            away_return_points_won=0.40,
            home_break_points_faced=12,
            away_break_points_faced=10,
            home_break_points_converted=4,
            away_break_points_converted=3,
            home_sets_won=2,
            away_sets_won=1,
            current_set=3,
            games_in_set=5,
            home_games_won_in_set=3,
            away_games_won_in_set=2,
            home_match_points=2,
            away_match_points=1,
            home_tournament_experience=5,
            away_tournament_experience=2,
            home_tournament_round=2,  # QF
            away_tournament_round=1,  # R16
            home_days_since_last_match=2,
            away_days_since_last_match=7,
            home_travel_distance=1500.0,
            away_travel_distance=3200.0,
            match_importance=0.95,  # Final
        )
        assert features is not None
        assert features.surface_type == "clay"
        assert features.ranking_diff == -3  # 5 - 8
        assert features.seed_diff == -1  # 2 - 3
        assert features.h2h_matches_played == 8
        assert features.sets_in_head2head == 12
        assert features.home_recent_win_rate == 0.6  # 3/5
        assert features.away_recent_win_rate == 0.6  # 3/5
        assert features.home_tournament_experience == 5
        assert features.away_tournament_experience == 2
        assert features.home_tournament_round == 2
        assert features.away_tournament_round == 1
        assert features.home_days_since_last_match == 2
        assert features.away_days_since_last_match == 7
        assert features.home_travel_distance == 1500.0
        assert features.away_travel_distance == 3200.0
        assert features.match_importance == 0.95

    def test_build_features_feature_count(self) -> None:
        """Test that built features have correct count via to_model_input."""
        features = TennisFeatureBuilder.build_features(
            surface_type="hard",
            home_ranking=10,
            away_ranking=5,
            home_seed=1,
            away_seed=2,
            h2h_data={"matches_played": 2, "home_wins": 1, "away_wins": 1,
                     "sets_home": 3, "sets_away": 1, "last_5": [1, 0]},
            home_recent_form=[1, 0, 1, 0, 1],
            away_recent_form=[0, 1, 0, 1, 0],
            home_aces_per_match=5.0,
            away_aces_per_match=3.0,
            home_double_faults_per_match=1.0,
            away_double_faults_per_match=2.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.60,
            home_first_serve_points_won=0.70,
            away_first_serve_points_won=0.62,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.40,
            home_return_points_won=0.42,
            away_return_points_won=0.38,
            home_break_points_faced=5,
            away_break_points_faced=3,
            home_break_points_converted=2,
            away_break_points_converted=1,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
        )
        model_input = features.to_model_input()
        assert len(model_input) == 35, (
            f"Expected 35 features, got {len(model_input)}"
        )

    def test_build_features_with_current_set_state(self) -> None:
        """Test building features with current set state."""
        features = TennisFeatureBuilder.build_features(
            surface_type="grass",
            home_ranking=3,
            away_ranking=7,
            home_seed=1,
            away_seed=4,
            h2h_data={"matches_played": 6, "home_wins": 3, "away_wins": 3,
                     "sets_home": 8, "sets_away": 4, "last_5": [1, 0, 1, 1, 0]},
            home_recent_form=[1, 1, 0, 1, 0],
            away_recent_form=[0, 1, 1, 0, 1],
            home_aces_per_match=6.0,
            away_aces_per_match=4.0,
            home_double_faults_per_match=1.5,
            away_double_faults_per_match=1.0,
            home_first_serve_pct=0.70,
            away_first_serve_pct=0.65,
            home_first_serve_points_won=0.75,
            away_first_serve_points_won=0.68,
            home_second_serve_points_won=0.50,
            away_second_serve_points_won=0.44,
            home_return_points_won=0.45,
            away_return_points_won=0.40,
            home_break_points_faced=8,
            away_break_points_faced=6,
            home_break_points_converted=3,
            away_break_points_converted=2,
            home_sets_won=2,
            away_sets_won=1,
            current_set=4,
            games_in_set=5,
            home_games_won_in_set=3,
            away_games_won_in_set=2,
            home_match_points=1,
            away_match_points=0,
            home_tournament_experience=8,
            away_tournament_experience=3,
            home_tournament_round=4,  # Final
            away_tournament_round=2,  # SF
            home_days_since_last_match=1,
            away_days_since_last_match=3,
            home_travel_distance=800.0,
            away_travel_distance=2100.0,
            match_importance=1.0,
        )
        assert features is not None
        assert features.surface_type == "grass"
        assert features.ranking_diff == -4  # 3 - 7
        assert features.current_set == 4
        assert features.games_in_set == 5
        assert features.home_games_won_in_set == 3
        assert features.away_games_won_in_set == 2
        assert features.home_sets_won == 2
        assert features.away_sets_won == 1
        assert features.current_set == 4
        assert features.home_tournament_round == 4
        assert features.away_tournament_round == 2
        assert features.home_days_since_last_match == 1
        assert features.away_days_since_last_match == 3
        assert features.home_tournament_experience == 8
        assert features.match_importance == 1.0

    def test_build_features_h2h_last_5(self) -> None:
        """Test H2H last 5 matches calculation."""
        # Home wins 3 of last 5
        features = TennisFeatureBuilder.build_features(
            surface_type="hard",
            home_ranking=5,
            away_ranking=5,
            home_seed=0,
            away_seed=0,
            h2h_data={"matches_played": 10, "home_wins": 6, "away_wins": 4,
                     "sets_home": 10, "sets_away": 8, "last_5": [1, 0, 1, 1, 0]},
            home_recent_form=[1, 0, 1, 0, 1],
            away_recent_form=[0, 1, 0, 1, 0],
            home_aces_per_match=5.0,
            away_aces_per_match=5.0,
            home_double_faults_per_match=1.0,
            away_double_faults_per_match=1.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.65,
            home_first_serve_points_won=0.70,
            away_first_serve_points_won=0.70,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.45,
            home_return_points_won=0.40,
            away_return_points_won=0.40,
            home_break_points_faced=5,
            away_break_points_faced=5,
            home_break_points_converted=2,
            away_break_points_converted=2,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
        )
        # h2h_last_5_home_wins should be 3 (indices 0, 2, 3 are 1)
        assert features.h2h_last_5_home_wins == 3
        # h2h_last_5_away_wins should be 2 (indices 1, 3 are 0... wait, let me recalculate)
        # last_5 = [1, 0, 1, 1, 0] -> home wins when value is 1: indices 0, 2, 3 = 3 wins
        # away wins when value is 0: indices 1, 4 = 2 wins
        assert features.h2h_last_5_away_wins == 2


class TestTennisModels:
    """Tests for tennis models (SQLAlchemy-style)."""

    def test_court_surface_enum(self) -> None:
        """Test CourtSurface enum values."""
        assert CourtSurface.CLAY.value == "clay"
        assert CourtSurface.GRASS.value == "grass"
        assert CourtSurface.HARD.value == "hard"
        assert CourtSurface.CARPET.value == "carpet"

    def test_tennis_match_features_defaults(self) -> None:
        """Test TennisMatchFeatures default initialization."""
        features = TennisMatchFeatures()
        assert isinstance(features, TennisMatchFeatures)
        assert features.feature_count == 35

    def test_player_rating_defaults(self) -> None:
        """Test TennisPlayerRating default initialization."""
        rating = TennisPlayerRating(
            overall_rating=1500.0,
            first_serve_rating=1500.0,
            return_rating=1500.0,
            break_point_rating=1500.0,
            ace_rating=1500.0,
            double_fault_rating=1500.0,
            recent_form=[],
            form_rating=1500.0,
            matches_on_surface=0,
            matches_played=0,
            wins_on_surface=0,
            win_rate_on_surface=0.0,
            ranking_points=0,
            current_ranking=0,
        )
        assert rating.overall_rating == 1500.0
        assert rating.first_serve_rating == 1500.0
        assert rating.return_rating == 1500.0
        assert rating.break_point_rating == 1500.0
        assert rating.ace_rating == 1500.0
        assert rating.double_fault_rating == 1500.0
        assert rating.recent_form == []
        assert rating.form_rating == 1500.0
        assert rating.matches_on_surface == 0
        assert rating.matches_played == 0
        assert rating.wins_on_surface == 0
        assert rating.win_rate_on_surface == 0.0
        assert rating.ranking_points == 0
        assert rating.current_ranking == 0

    def test_player_rating_update_after_match(self) -> None:
        """Test TennisPlayerRating.update_after_match method."""
        rating = TennisPlayerRating(
            overall_rating=1500.0,
            matches_played=0,
            wins_on_surface=0,
            matches_on_surface=0,
            surface_type="hard",
            ranking_points=0,
            current_ranking=100,
            double_fault_rating=1500.0,
            ace_rating=1500.0,
            break_point_rating=1500.0,
            first_serve_rating=1500.0,
            return_rating=1500.0,
            form_rating=1500.0,
            recent_form=[],
        )
        rating.update_after_match(
            won=True,
            sets_won=3,
            games_won=6,
            double_faults=2,
            aces=5,
            break_points_converted=3,
            break_points_faced=8,
        )
        assert rating.matches_played == 1
        assert rating.wins_on_surface == 1
        assert rating.win_rate_on_surface == 1.0
        assert rating.ranking_points == 50  # +50 for winning
        # current_ranking = max(1, 100 - (ranking_points // 100)) = max(1, 100 - 0) = 100
        assert rating.current_ranking == 100

    def test_player_rating_update_loss(self) -> None:
        """Test TennisPlayerRating update after a loss."""
        rating = TennisPlayerRating(
            overall_rating=1500.0,
            matches_played=0,
            wins_on_surface=0,
            matches_on_surface=0,
            surface_type="hard",
            ranking_points=0,
            current_ranking=100,
            double_fault_rating=1500.0,
            ace_rating=1500.0,
            break_point_rating=1500.0,
            first_serve_rating=1500.0,
            return_rating=1500.0,
            form_rating=1500.0,
            recent_form=[],
        )
        rating.update_after_match(
            won=False,
            sets_won=0,
            games_won=2,
            double_faults=3,
            aces=2,
            break_points_converted=1,
            break_points_faced=5,
        )
        assert rating.matches_played == 1
        assert rating.wins_on_surface == 0
        assert rating.win_rate_on_surface == 0.0
        assert rating.ranking_points == -25  # -25 for losing
        # current_ranking = max(1, 100 - (ranking_points // 100))
        # ranking_points // 100 = -25 // 100 = -1 (Python floor division)
        # 100 - (-1) = 101, max(1, 101) = 101
        assert rating.current_ranking == 101

    def test_tournament_surface_performance(self) -> None:
        """Test surface-specific rating updates."""
        rating = TennisPlayerRating(
            surface_type="grass",
            overall_rating=1500.0,
            matches_played=0,
            wins_on_surface=0,
            matches_on_surface=0,
            ranking_points=0,
            current_ranking=100,
            double_fault_rating=1500.0,
            ace_rating=1500.0,
            break_point_rating=1500.0,
            first_serve_rating=1500.0,
            return_rating=1500.0,
            form_rating=1500.0,
            recent_form=[],
        )
        rating.update_after_match(
            won=True,
            sets_won=3,
            games_won=6,
        )
        assert rating.surface_type == "grass"
        assert rating.matches_on_surface == 1  # should increment for matching surface
        assert rating.wins_on_surface == 1

        # Test with different surface
        rating2 = TennisPlayerRating(
            surface_type="hard",
            overall_rating=1500.0,
            matches_played=0,
            wins_on_surface=0,
            matches_on_surface=0,
            ranking_points=0,
            current_ranking=100,
            double_fault_rating=1500.0,
            ace_rating=1500.0,
            break_point_rating=1500.0,
            first_serve_rating=1500.0,
            return_rating=1500.0,
            form_rating=1500.0,
            recent_form=[],
        )
        rating2.update_after_match(
            won=True,
            sets_won=3,
            games_won=6,
        )
        assert rating2.surface_type == "hard"
        assert rating2.matches_on_surface == 1

    def test_break_point_calculation(self) -> None:
        """Test break point conversion percentage."""
        # 4/12 = 0.333
        features = TennisMatchFeatures(
            home_break_points_faced=12,
            home_break_points_converted=4,
        )
        assert abs(features.home_break_points_conversion_pct - 0.333) < 0.01

        # 0 faced, 0 converted -> should be 0
        features2 = TennisMatchFeatures(
            home_break_points_faced=0,
            home_break_points_converted=0,
        )
        assert features2.home_break_points_conversion_pct == 0.0

    def test_momentum_index_calculation(self) -> None:
        """Test momentum index is calculated correctly."""
        # With perfect recent form (5/5) and perfect h2h (3/3 home wins)
        features = TennisFeatureBuilder.build_features(
            surface_type="hard",
            home_ranking=5,
            away_ranking=5,
            home_seed=0,
            away_seed=0,
            h2h_data={"matches_played": 3, "home_wins": 3, "away_wins": 0,
                     "sets_home": 5, "sets_away": 1, "last_5": [1, 1, 1]},
            home_recent_form=[1, 1, 1, 1, 1],  # 5/5
            away_recent_form=[0, 0, 0, 0, 0],  # 0/5
            home_aces_per_match=5.0,
            away_aces_per_match=5.0,
            home_double_faults_per_match=1.0,
            away_double_faults_per_match=1.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.65,
            home_first_serve_points_won=0.70,
            away_first_serve_points_won=0.70,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.45,
            home_return_points_won=0.45,
            away_return_points_won=0.45,
            home_break_points_faced=0,
            away_break_points_faced=0,
            home_break_points_converted=0,
            away_break_points_converted=0,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
        )
        # home_momentum = (1.0 * 0.6 + (3/3) * 0.4) = 0.6 + 0.4 = 1.0
        assert abs(features.home_momentum_index - 1.0) < 0.01
        # away_momentum = (0.0 * 0.6 + (0/3) * 0.4) = 0
        assert abs(features.away_momentum_index - 0.0) < 0.01

    def test_pressure_index_calculation(self) -> None:
        """Test pressure index based on break points and momentum."""
        # With break points faced/converted and momentum
        features = TennisFeatureBuilder.build_features(
            surface_type="hard",
            home_ranking=5,
            away_ranking=5,
            home_seed=0,
            away_seed=0,
            h2h_data={"matches_played": 2, "home_wins": 1, "away_wins": 1,
                     "sets_home": 2, "sets_away": 1, "last_5": [1, 0]},
            home_recent_form=[1, 1, 1, 1, 1],  # 1.0 win rate
            away_recent_form=[0, 0, 0, 0, 0],  # 0.0 win rate
            home_aces_per_match=5.0,
            away_aces_per_match=5.0,
            home_double_faults_per_match=1.0,
            away_double_faults_per_match=1.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.65,
            home_first_serve_points_won=0.70,
            away_first_serve_points_won=0.70,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.45,
            home_return_points_won=0.45,
            away_return_points_won=0.45,
            home_break_points_faced=4,
            away_break_points_faced=2,
            home_break_points_converted=2,
            away_break_points_converted=1,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
            match_importance=1.0,
        )
        # total_bp_faced = 4 + 2 = 6
        # total_bp_converted = 2 + 1 = 3
        # pressure = 3/6 = 0.5
        # home_momentum = 1.0 * 0.6 + (1/2) * 0.4 = 0.6 + 0.2 = 0.8
        # home_pressure = 0.5 * 0.8 = 0.4
        assert abs(features.home_pressure_index - 0.4) < 0.05

    def test_momentum_pressure_interaction(self) -> None:
        """Test that pressure index is momentum-weighted."""
        # High momentum (1.0) * high pressure (1.0) = 1.0
        features = TennisFeatureBuilder.build_features(
            surface_type="hard",
            home_ranking=5,
            away_ranking=5,
            home_seed=0,
            away_seed=0,
            h2h_data={"matches_played": 3, "home_wins": 3, "away_wins": 0,
                     "sets_home": 5, "sets_away": 1, "last_5": [1, 1, 1]},
            home_recent_form=[1, 1, 1, 1, 1],  # 5/5 = 1.0 momentum
            away_recent_form=[0, 0, 0, 0, 0],
            home_aces_per_match=5.0,
            away_aces_per_match=5.0,
            home_double_faults_per_match=1.0,
            away_double_faults_per_match=1.0,
            home_first_serve_pct=0.65,
            away_first_serve_pct=0.65,
            home_first_serve_points_won=0.70,
            away_first_serve_points_won=0.70,
            home_second_serve_points_won=0.45,
            away_second_serve_points_won=0.45,
            home_return_points_won=0.45,
            away_return_points_won=0.45,
            home_break_points_faced=4,
            away_break_points_faced=2,
            home_break_points_converted=4,  # 4/4 = 1.0 pressure
            away_break_points_converted=2,
            home_sets_won=0,
            away_sets_won=0,
            current_set=1,
            games_in_set=0,
            home_games_won_in_set=0,
            away_games_won_in_set=0,
            home_match_points=0,
            away_match_points=0,
        )
        # home_pressure = pressure * momentum = 1.0 * 1.0 = 1.0
        assert abs(features.home_pressure_index - 1.0) < 0.01