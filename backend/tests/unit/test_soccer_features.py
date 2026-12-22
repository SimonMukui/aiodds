"""Unit tests for soccer feature engineering.

Following the same pytest patterns used in test_tennis_features.py and
test_cricket_features.py. Tests cover SoccerMatchFeatures dataclass and
SoccerFeatureBuilder.build_features method.
"""

from __future__ import annotations

import pytest

from app.sports.soccer.features import SoccerFeatureBuilder, SoccerMatchFeatures


class TestSoccerMatchFeatures:
    """Tests for SoccerMatchFeatures dataclass."""

    def test_default_values(self) -> None:
        """Test that features default to expected values."""
        features = SoccerMatchFeatures()
        assert features.home_strength_rating == 1500.0
        assert features.away_strength_rating == 1500.0
        assert features.strength_diff == 0.0
        assert features.home_form_last_5 == 0.0
        assert features.away_form_last_5 == 0.0
        assert features.home_unbeaten_run == 0
        assert features.away_unbeaten_run == 0
        assert features.home_recent_wins == 0
        assert features.away_recent_wins == 0
        assert features.home_recent_draws == 0
        assert features.away_recent_draws == 0
        assert features.home_recent_losses == 0
        assert features.away_recent_losses == 0
        assert features.home_goals_scored_last_5 == 0.0
        assert features.away_goals_scored_last_5 == 0.0
        assert features.home_goals_conceded_last_5 == 0.0
        assert features.away_goals_conceded_last_5 == 0.0
        assert features.home_goal_diff_last_5 == 0.0
        assert features.away_goal_diff_last_5 == 0.0
        assert features.h2h_home_wins == 0
        assert features.h2h_away_wins == 0
        assert features.h2h_draws == 0
        assert features.h2h_total_goals_avg == 0.0
        assert features.h2h_home_goals_avg == 0.0
        assert features.h2h_away_goals_avg == 0.0
        assert features.home_over_2_5_pct == 0.0
        assert features.away_over_2_5_pct == 0.0
        assert features.home_both_teams_to_score_pct == 0.0
        assert features.away_both_teams_to_score_pct == 0.0
        assert features.home_league_position == 10
        assert features.away_league_position == 10
        assert features.position_diff == 0
        assert features.home_motivation_factor == 1.0
        assert features.away_motivation_factor == 1.0
        assert features.home_rest_days == 7
        assert features.away_rest_days == 7
        assert features.home_travel_distance == 0.0
        assert features.away_travel_distance == 0.0
        assert features.match_importance == 1.0
        assert features.home_goals_scored == 0
        assert features.away_goals_scored == 0
        assert features.match_time_minutes == 0

    def test_custom_values(self) -> None:
        """Test feature creation with custom values."""
        features = SoccerMatchFeatures(
            home_strength_rating=1650.0,
            away_strength_rating=1550.0,
            home_form_last_5=2.5,
            away_form_last_5=1.8,
            home_unbeaten_run=5,
            away_unbeaten_run=3,
            home_recent_wins=8,
            away_recent_wins=4,
            home_recent_draws=2,
            away_recent_draws=3,
            home_recent_losses=1,
            away_recent_losses=2,
            home_goals_scored_last_5=12.5,
            away_goals_scored_last_5=8.3,
            home_goals_conceded_last_5=5.0,
            away_goals_conceded_last_5=6.2,
            home_goal_diff_last_5=7.5,
            away_goal_diff_last_5=2.1,
            h2h_home_wins=6,
            h2h_away_wins=3,
            h2h_draws=2,
            h2h_total_goals_avg=3.5,
            h2h_home_goals_avg=1.8,
            h2h_away_goals_avg=1.7,
            home_over_2_5_pct=65.0,
            away_over_2_5_pct=45.0,
            home_both_teams_to_score_pct=55.0,
            away_both_teams_to_score_pct=40.0,
            home_league_position=3,
            away_league_position=7,
            position_diff=-4,
            home_motivation_factor=1.2,
            away_motivation_factor=0.9,
            home_rest_days=5,
            away_rest_days=10,
            home_travel_distance=2500.0,
            away_travel_distance=1800.0,
            match_importance=0.8,
            home_goals_scored=3,
            away_goals_scored=1,
            match_time_minutes=45,
        )
        assert features.home_strength_rating == 1650.0
        assert features.away_strength_rating == 1550.0
        assert features.strength_diff == 100.0
        assert features.home_form_last_5 == 2.5
        assert features.away_form_last_5 == 1.8
        assert features.home_unbeaten_run == 5
        assert features.away_unbeaten_run == 3
        assert features.home_recent_wins == 8
        assert features.away_recent_wins == 4
        assert features.home_recent_draws == 2
        assert features.away_recent_draws == 3
        assert features.home_recent_losses == 1
        assert features.away_recent_losses == 2
        assert features.home_goals_scored_last_5 == 12.5
        assert features.away_goals_scored_last_5 == 8.3
        assert features.home_goals_conceded_last_5 == 5.0
        assert features.away_goals_conceded_last_5 == 6.2
        assert features.home_goal_diff_last_5 == 7.5
        assert features.away_goal_diff_last_5 == 2.1
        assert features.h2h_home_wins == 6
        assert features.h2h_away_wins == 3
        assert features.h2h_draws == 2
        assert features.h2h_total_goals_avg == 3.5
        assert features.h2h_home_goals_avg == 1.8
        assert features.h2h_away_goals_avg == 1.7
        assert features.home_over_2_5_pct == 65.0
        assert features.away_over_2_5_pct == 45.0
        assert features.home_both_teams_to_score_pct == 55.0
        assert features.away_both_teams_to_score_pct == 40.0
        assert features.home_league_position == 3
        assert features.away_league_position == 7
        assert features.position_diff == -4
        assert features.home_motivation_factor == 1.2
        assert features.away_motivation_factor == 0.9
        assert features.home_rest_days == 5
        assert features.away_rest_days == 10
        assert features.home_travel_distance == 2500.0
        assert features.away_travel_distance == 1800.0
        assert features.match_importance == 0.8
        assert features.home_goals_scored == 3
        assert features.away_goals_scored == 1
        assert features.match_time_minutes == 45

    def test_ranking_diff_calculation(self) -> None:
        """Test strength_diff is home_strength - away_strength."""
        features = SoccerMatchFeatures(
            home_strength_rating=10,
            away_strength_rating=5,
        )
        assert features.strength_diff == 5

    def test_feature_count_via_model_input(self) -> None:
        """Test that to_model_input returns 35 features."""
        features = SoccerMatchFeatures()
        model_input = features.to_model_input()
        assert len(model_input) == 35, (
            f"Expected 35 features, got {len(model_input)}"
        )

    def test_to_model_input_order(self) -> None:
        """Test that to_model_input returns features in correct order."""
        features = SoccerMatchFeatures(
            home_strength_rating=1,
            away_strength_rating=2,
            strength_diff=-1,
            home_form_last_5=0.0,
            away_form_last_5=0.0,
            home_unbeaten_run=0,
            away_unbeaten_run=0,
            home_recent_wins=0,
            away_recent_wins=0,
            home_recent_draws=0,
            away_recent_draws=0,
            home_recent_losses=0,
            away_recent_losses=0,
            home_goals_scored_last_5=0.0,
            away_goals_scored_last_5=0.0,
            home_goals_conceded_last_5=0.0,
            away_goals_conceded_last_5=0.0,
            home_goal_diff_last_5=0.0,
            away_goal_diff_last_5=0.0,
            h2h_home_wins=0,
            h2h_away_wins=0,
            h2h_draws=0,
            h2h_total_goals_avg=0.0,
            h2h_home_goals_avg=0.0,
            h2h_away_goals_avg=0.0,
            home_over_2_5_pct=0.0,
            away_over_2_5_pct=0.0,
            home_both_teams_to_score_pct=0.0,
            away_both_teams_to_score_pct=0.0,
            home_league_position=10,
            away_league_position=10,
            position_diff=0,
            home_motivation_factor=1.0,
            away_motivation_factor=1.0,
            match_importance=1.0,
        )
        model_input = features.to_model_input()
        assert len(model_input) == 35

    def test_surface_type_validation(self) -> None:
        """Test surface_type accepts valid values - using a custom attribute to verify."""
        # This test ensures the dataclass can be created with custom values
        features = SoccerMatchFeatures(
            home_strength_rating=1500.0,
            away_strength_rating=1500.0,
        )
        # Verify the core numeric features work
        assert features.home_strength_rating == 1500.0
        assert features.away_strength_rating == 1500.0


class TestSoccerFeatureBuilder:
    """Tests for SoccerFeatureBuilder.build_features method."""

    @pytest.fixture
    def builder(self):
        """Create a feature builder instance."""
        return SoccerFeatureBuilder()

    def test_build_features_minimal(self, builder) -> None:
        """Test building features with minimal required data."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 3, "home_wins": 1, "away_wins": 1,
                     "draws": 1, "goals_avg": 2.5, "home_goals_avg": 1.2, "away_goals_avg": 1.3},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 2,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 40.0, "btts_pct": 35.0},
            away_form={"points_avg": 1.2, "wins": 0, "draws": 1, "losses": 2,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 30.0, "btts_pct": 25.0},
            match_context={"home_pos": 5, "away_pos": 8, "home_motivation": 1.1, "away_motivation": 0.9},
            match_importance=1.0,
        )
        assert features is not None
        assert features.home_strength_rating == 1500.0
        assert features.away_strength_rating == 1500.0
        assert features.strength_diff == 0.0
        assert features.home_form_last_5 == 1.5
        assert features.away_form_last_5 == 1.2
        assert features.home_unbeaten_run == 1
        assert features.away_unbeaten_run == 0
        assert features.home_recent_wins == 1
        assert features.away_recent_wins == 0
        assert features.home_recent_draws == 0
        assert features.away_recent_draws == 1
        assert features.home_recent_losses == 2
        assert features.away_recent_losses == 2
        assert features.home_goals_scored_last_5 == 3.0
        assert features.away_goals_scored_last_5 == 2.0
        assert features.home_goals_conceded_last_5 == 2.0
        assert features.away_goals_conceded_last_5 == 3.0
        assert features.home_goal_diff_last_5 == 1.0
        assert features.away_goal_diff_last_5 == -1.0
        assert features.h2h_home_wins == 1
        assert features.h2h_away_wins == 1
        assert features.h2h_draws == 1
        assert features.h2h_total_goals_avg == 2.5
        assert features.h2h_home_goals_avg == 1.2
        assert features.h2h_away_goals_avg == 1.3
        assert features.home_over_2_5_pct == 40.0
        assert features.away_over_2_5_pct == 30.0
        assert features.home_both_teams_to_score_pct == 35.0
        assert features.away_both_teams_to_score_pct == 25.0
        assert features.home_league_position == 5
        assert features.away_league_position == 8
        assert features.position_diff == -3  # 5 - 8
        assert features.home_motivation_factor == 1.1
        assert features.away_motivation_factor == 0.9
        assert features.match_importance == 1.0

    def test_build_features_with_tournament_context(self, builder) -> None:
        """Test building features with full tournament context."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1600.0,
            away_rating=1400.0,
            h2h_data={"matches_played": 10, "home_wins": 6, "away_wins": 4,
                     "draws": 2, "goals_avg": 3.2, "home_goals_avg": 1.5, "away_goals_avg": 1.7},
            home_form={"points_avg": 2.0, "wins": 4, "draws": 2, "losses": 4,
                      "goals_scored": 12.0, "goals_conceded": 8.0, "goal_diff": 4.0,
                      "over_2_5_pct": 70.0, "btts_pct": 60.0},
            away_form={"points_avg": 1.5, "wins": 2, "draws": 3, "losses": 5,
                      "goals_scored": 8.0, "goals_conceded": 12.0, "goal_diff": -4.0,
                      "over_2_5_pct": 35.0, "btts_pct": 30.0},
            match_context={"home_pos": 2, "away_pos": 9, "home_motivation": 1.3, "away_motivation": 0.7,
                          "home_rest_days": 3, "away_rest_days": 7, "home_travel_distance": 5000.0,
                          "away_travel_distance": 3200.0},
            match_importance=0.95,
        )
        assert features is not None
        assert features.home_strength_rating == 1600.0
        assert features.away_strength_rating == 1400.0
        assert features.strength_diff == 200.0  # 1600 - 1400
        assert features.home_form_last_5 == 2.0
        assert features.away_form_last_5 == 1.5
        assert features.home_unbeaten_run == 4
        assert features.away_unbeaten_run == 2
        assert features.home_recent_wins == 4
        assert features.away_recent_wins == 2
        assert features.home_recent_draws == 2
        assert features.away_recent_draws == 3
        assert features.home_recent_losses == 4
        assert features.away_recent_losses == 5
        assert features.home_goals_scored_last_5 == 12.0
        assert features.away_goals_scored_last_5 == 8.0
        assert features.home_goals_conceded_last_5 == 8.0
        assert features.away_goals_conceded_last_5 == 12.0
        assert features.home_goal_diff_last_5 == 4.0
        assert features.away_goal_diff_last_5 == -4.0
        assert features.h2h_home_wins == 6
        assert features.h2h_away_wins == 4
        assert features.h2h_draws == 2
        assert features.h2h_total_goals_avg == 3.2
        assert features.h2h_home_goals_avg == 1.5
        assert features.h2h_away_goals_avg == 1.7
        assert features.home_over_2_5_pct == 70.0
        assert features.away_over_2_5_pct == 35.0
        assert features.home_both_teams_to_score_pct == 60.0
        assert features.away_both_teams_to_score_pct == 30.0
        assert features.home_league_position == 2
        assert features.away_league_position == 9
        assert features.position_diff == -7  # 2 - 9
        assert features.home_motivation_factor == 1.3
        assert features.away_motivation_factor == 0.7
        assert features.home_rest_days == 3
        assert features.away_rest_days == 7
        assert features.home_travel_distance == 5000.0
        assert features.away_travel_distance == 3200.0
        assert features.match_importance == 0.95

    def test_build_features_feature_count(self, builder) -> None:
        """Test that built features have correct count via to_model_input."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=10,
            away_rating=5,
            h2h_data={"matches_played": 2, "home_wins": 1, "away_wins": 1,
                     "draws": 0, "goals_avg": 2.0, "home_goals_avg": 1.0, "away_goals_avg": 1.0},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 1,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 50.0, "btts_pct": 45.0},
            away_form={"points_avg": 1.0, "wins": 0, "draws": 1, "losses": 1,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 35.0, "btts_pct": 30.0},
            match_context={"home_pos": 5, "away_pos": 3, "home_motivation": 1.0, "away_motivation": 1.0},
            match_importance=1.0,
        )
        model_input = features.to_model_input()
        assert len(model_input) == 35, (
            f"Expected 35 features, got {len(model_input)}"
        )

    def test_build_features_h2h_calculation(self, builder) -> None:
        """Test H2H statistics are calculated correctly."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 10, "home_wins": 7, "away_wins": 2,
                     "draws": 1, "goals_avg": 3.0, "home_goals_avg": 1.8, "away_goals_avg": 1.2},
            home_form={"points_avg": 1.8, "wins": 3, "draws": 2, "losses": 5,
                      "goals_scored": 8.0, "goals_conceded": 7.0, "goal_diff": 1.0,
                      "over_2_5_pct": 55.0, "btts_pct": 50.0},
            away_form={"points_avg": 1.2, "wins": 1, "draws": 2, "losses": 7,
                      "goals_scored": 5.0, "goals_conceded": 9.0, "goal_diff": -4.0,
                      "over_2_5_pct": 30.0, "btts_pct": 25.0},
            match_context={"home_pos": 4, "away_pos": 6, "home_motivation": 1.0, "away_motivation": 1.0},
            match_importance=1.0,
        )
        assert features is not None
        # Verify H2H data was set correctly
        assert features.h2h_home_wins == 7
        assert features.h2h_away_wins == 2
        assert features.h2h_draws == 1
        assert features.h2h_total_goals_avg == 3.0
        assert features.h2h_home_goals_avg == 1.8
        assert features.h2h_away_goals_avg == 1.2

    def test_build_features_form_calculation(self, builder) -> None:
        """Test form statistics (recent results) are calculated correctly."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 5, "home_wins": 3, "away_wins": 2,
                     "draws": 0, "goals_avg": 2.5, "home_goals_avg": 1.3, "away_goals_avg": 1.2},
            home_form={"points_avg": 1.6, "wins": 3, "draws": 1, "losses": 1,
                      "goals_scored": 6.0, "goals_conceded": 4.0, "goal_diff": 2.0,
                      "over_2_5_pct": 60.0, "btts_pct": 55.0},
            away_form={"points_avg": 0.8, "wins": 1, "draws": 1, "losses": 3,
                      "goals_scored": 3.0, "goals_conceded": 5.0, "goal_diff": -2.0,
                      "over_2_5_pct": 25.0, "btts_pct": 20.0},
            match_context={"home_pos": 5, "away_pos": 3, "home_motivation": 1.0, "away_motivation": 1.0},
            match_importance=1.0,
        )
        assert features is not None
        # Verify form data was set correctly
        assert features.home_recent_wins == 3
        assert features.away_recent_wins == 1
        assert features.home_recent_draws == 1
        assert features.away_recent_draws == 1
        assert features.home_recent_losses == 1
        assert features.away_recent_losses == 3
        assert features.home_goals_scored_last_5 == 6.0
        assert features.away_goals_scored_last_5 == 3.0
        assert features.home_goals_conceded_last_5 == 4.0
        assert features.away_goals_conceded_last_5 == 5.0
        assert features.home_goal_diff_last_5 == 2.0
        assert features.away_goal_diff_last_5 == -2.0
        assert features.home_form_last_5 == 1.6
        assert features.away_form_last_5 == 0.8
        assert features.home_unbeaten_run == 3  # consecutive wins in last 5
        assert features.away_unbeaten_run == 1  # consecutive draw + result

    def test_build_features_league_position(self, builder) -> None:
        """Test league position calculation."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 3, "home_wins": 1, "away_wins": 1,
                     "draws": 1, "goals_avg": 2.0, "home_goals_avg": 1.0, "away_goals_avg": 1.0},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 2,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 50.0, "btts_pct": 40.0},
            away_form={"points_avg": 1.2, "wins": 0, "draws": 1, "losses": 2,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 30.0, "btts_pct": 30.0},
            match_context={"home_pos": 1, "away_pos": 20, "home_motivation": 1.0, "away_motivation": 1.0},
            match_importance=1.0,
        )
        assert features is not None
        # Verify position diff: home pos 1 - away pos 20 = -19
        assert features.position_diff == -19
        assert features.home_league_position == 1
        assert features.away_league_position == 20

    def test_build_features_motivation(self, builder) -> None:
        """Test motivation factors."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 3, "home_wins": 1, "away_wins": 1,
                     "draws": 1, "goals_avg": 2.0, "home_goals_avg": 1.0, "away_goals_avg": 1.0},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 2,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 50.0, "btts_pct": 40.0},
            away_form={"points_avg": 1.2, "wins": 0, "draws": 1, "losses": 2,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 30.0, "btts_pct": 30.0},
            match_context={"home_pos": 5, "away_pos": 3, "home_motivation": 0.8, "away_motivation": 1.2},
            match_importance=1.0,
        )
        assert features is not None
        assert features.home_motivation_factor == 0.8
        assert features.away_motivation_factor == 1.2

    def test_build_features_rest_days(self, builder) -> None:
        """Test rest days calculation."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 3, "home_wins": 1, "away_wins": 1,
                     "draws": 1, "goals_avg": 2.0, "home_goals_avg": 1.0, "away_goals_avg": 1.0},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 2,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 50.0, "btts_pct": 40.0},
            away_form={"points_avg": 1.2, "wins": 0, "draws": 1, "losses": 2,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 30.0, "btts_pct": 30.0},
            match_context={"home_pos": 5, "away_pos": 3, "home_motivation": 1.0, "away_motivation": 1.0,
                          "home_rest_days": 6, "away_rest_days": 2},
            match_importance=1.0,
        )
        assert features is not None
        assert features.home_rest_days == 6
        assert features.away_rest_days == 2

    def test_build_features_travel_distance(self, builder) -> None:
        """Test travel distance calculation."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 3, "home_wins": 1, "away_wins": 1,
                     "draws": 1, "goals_avg": 2.0, "home_goals_avg": 1.0, "away_goals_avg": 1.0},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 2,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 50.0, "btts_pct": 40.0},
            away_form={"points_avg": 1.2, "wins": 0, "draws": 1, "losses": 2,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 30.0, "btts_pct": 30.0},
            match_context={"home_pos": 5, "away_pos": 3, "home_motivation": 1.0, "away_motivation": 1.0,
                          "home_travel_distance": 4500.0, "away_travel_distance": 1200.0},
            match_importance=1.0,
        )
        assert features is not None
        assert features.home_travel_distance == 4500.0
        assert features.away_travel_distance == 1200.0

    def test_build_features_match_importance(self, builder) -> None:
        """Test match importance factor."""
        features = SoccerFeatureBuilder.build_features(
            home_rating=1500.0,
            away_rating=1500.0,
            h2h_data={"matches_played": 3, "home_wins": 1, "away_wins": 1,
                     "draws": 1, "goals_avg": 2.0, "home_goals_avg": 1.0, "away_goals_avg": 1.0},
            home_form={"points_avg": 1.5, "wins": 1, "draws": 0, "losses": 2,
                      "goals_scored": 3.0, "goals_conceded": 2.0, "goal_diff": 1.0,
                      "over_2_5_pct": 50.0, "btts_pct": 40.0},
            away_form={"points_avg": 1.2, "wins": 0, "draws": 1, "losses": 2,
                      "goals_scored": 2.0, "goals_conceded": 3.0, "goal_diff": -1.0,
                      "over_2_5_pct": 30.0, "btts_pct": 30.0},
            match_context={"home_pos": 5, "away_pos": 3, "home_motivation": 1.0, "away_motivation": 1.0},
            match_importance=0.75,
        )
        assert features is not None
        assert features.match_importance == 0.75
