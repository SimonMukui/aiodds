"""Unit tests for basketball feature engineering."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.models.basketball import BasketballMatchState, BasketballSetStats, BasketballTeamRating
from app.models.match import Match
from app.sports.basketball.features import BasketballFeatureBuilder, BasketballMatchFeatures


class TestBasketballMatchFeatures:
    """Test BasketballMatchFeatures dataclass."""

    def test_default_values(self):
        """Test default values for all features."""
        features = BasketballMatchFeatures(
            match_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
        )

        # Check defaults
        assert features.home_team_rating_overall == 1500.0
        assert features.away_team_rating_overall == 1500.0
        assert features.rating_diff_overall == 0.0
        assert features.current_quarter == 1
        assert features.home_score == 0
        assert features.away_score == 0
        assert features.point_diff == 0
        assert features.is_overtime is False
        assert features.home_shooting_pct == 0.0
        assert features.away_shooting_pct == 0.0

    def test_custom_values(self):
        """Test custom feature values."""
        features = BasketballMatchFeatures(
            match_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
            home_team_rating_overall=1650.0,
            away_team_rating_overall=1550.0,
            rating_diff_overall=100.0,
            current_quarter=3,
            home_score=85,
            away_score=78,
            point_diff=7,
            is_overtime=True,
            home_shooting_pct=0.48,
            home_three_pct=0.42,
        )

        assert features.rating_diff_overall == 100.0
        assert features.current_quarter == 3
        assert features.point_diff == 7
        assert features.is_overtime is True
        assert features.home_shooting_pct == 0.48

    def test_to_dict(self):
        """Test conversion to dictionary."""
        features = BasketballMatchFeatures(
            match_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
        )

        feature_dict = features.to_dict()
        assert isinstance(feature_dict, dict)
        assert "match_id" in feature_dict
        assert "home_team_rating_overall" in feature_dict
        assert "current_quarter" in feature_dict

    def test_to_model_input(self):
        """Test conversion to model input array."""
        features = BasketballMatchFeatures(
            match_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
        )

        model_input = features.to_model_input()
        assert isinstance(model_input, list)
        assert len(model_input) == 35
        for val in model_input:
            assert isinstance(val, (int, float))


class TestBasketballFeatureBuilder:
    """Test BasketballFeatureBuilder class."""

    @pytest.fixture
    def builder(self):
        """Create a feature builder instance."""
        return BasketballFeatureBuilder()

    @pytest.fixture
    def sample_match(self):
        """Create a sample match for testing."""
        return Match(
            id=uuid4(),
            sport_id=uuid4(),
            competition_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
            status="live",
            match_format="best_of_4",
            scheduled_start=datetime.now(UTC) - timedelta(hours=1),
            actual_start=datetime.now(UTC) - timedelta(minutes=45),
            current_period=3,
            home_score=78,
            away_score=72,
        )

    @pytest.fixture
    def sample_match_state(self, sample_match):
        """Create a sample match state."""
        return BasketballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_quarter=3,
            quarters_to_play=4,
            max_quarters=4,
            home_score=78,
            away_score=72,
            home_timeouts=1,
            away_timeouts=2,
            period_clock=300,
            shot_clock=12,
            is_overtime=False,
        )

    @pytest.fixture
    def sample_home_rating(self, sample_match):
        """Create a sample home team rating."""
        return BasketballTeamRating(
            id=uuid4(),
            team_id=sample_match.home_team_id,
            competition_id=sample_match.competition_id,
            season="2024",
            overall_rating=1650.0,
            attack_rating=1630.0,
            defense_rating=1670.0,
            home_rating=1660.0,
            away_rating=1640.0,
            form_rating=1655.0,
            matches_analyzed=25,
            rating_confidence=0.85,
        )

    @pytest.fixture
    def sample_away_rating(self, sample_match):
        """Create a sample away team rating."""
        return BasketballTeamRating(
            id=uuid4(),
            team_id=sample_match.away_team_id,
            competition_id=sample_match.competition_id,
            season="2024",
            overall_rating=1550.0,
            attack_rating=1530.0,
            defense_rating=1570.0,
            home_rating=1560.0,
            away_rating=1540.0,
            form_rating=1545.0,
            matches_analyzed=20,
            rating_confidence=0.80,
        )

    @pytest.fixture
    def sample_quarter_stats(self, sample_match):
        """Create sample quarter statistics."""
        return [
            BasketballSetStats(
                id=uuid4(),
                match_id=sample_match.id,
                team_id=sample_match.home_team_id,
                quarter=1,
                points_won=25,
                field_goals_made=10,
                field_goals_attempted=22,
                three_pointers_made=3,
                three_pointers_attempted=8,
                free_throws_made=2,
                free_throws_attempted=3,
                offensive_rebounds=3,
                defensive_rebounds=7,
                turnovers=8,
                steals=2,
                blocks=4,
                assists=12,
                personal_fouls=8,
            ),
            BasketballSetStats(
                id=uuid4(),
                match_id=sample_match.id,
                team_id=sample_match.away_team_id,
                quarter=1,
                points_won=22,
                field_goals_made=9,
                field_goals_attempted=20,
                three_pointers_made=2,
                three_pointers_attempted=7,
                free_throws_made=2,
                free_throws_attempted=3,
                offensive_rebounds=2,
                defensive_rebounds=8,
                turnovers=6,
                steals=3,
                blocks=3,
                assists=10,
                personal_fouls=9,
            ),
        ]

    def test_build_features_minimal(self, builder, sample_match, sample_match_state):
        """Test building features with minimal data."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        assert features.match_id == sample_match.id
        assert features.home_team_id == sample_match.home_team_id
        assert features.away_team_id == sample_match.away_team_id
        assert features.current_quarter == 3
        assert features.home_score == 78
        assert features.away_score == 72
        assert features.point_diff == 6

    def test_build_features_with_ratings(
        self, builder, sample_match, sample_match_state, sample_home_rating, sample_away_rating
    ):
        """Test building features with team ratings."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
            home_rating=sample_home_rating,
            away_rating=sample_away_rating,
        )

        assert features.home_team_rating_overall == 1650.0
        assert features.away_team_rating_overall == 1550.0
        assert features.rating_diff_overall == 100.0
        assert features.home_attack_rating == 1630.0
        assert features.away_attack_rating == 1530.0
        assert features.form_diff == 1655.0 - 1545.0

    def test_build_features_with_quarter_stats(
        self, builder, sample_match, sample_match_state, sample_quarter_stats
    ):
        """Test building features with quarter statistics."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
            set_stats=sample_quarter_stats,
        )

        assert features.home_shooting_pct == pytest.approx(10/22, abs=0.01)  # 45.5%
        assert features.away_shooting_pct == pytest.approx(9/20, abs=0.01)  # 45.0%

    def test_build_features_overntime(self, builder, sample_match):
        """Test features with overtime."""
        match_state = BasketballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_quarter=5,
            quarters_to_play=4,
            max_quarters=5,
            home_score=95,
            away_score=92,
            is_overtime=True,
            period_clock=0,
            shot_clock=0,
        )

        features = builder.build_features(
            match=sample_match,
            match_state=match_state,
        )

        assert features.is_overtime is True
        assert features.current_quarter == 5

    def test_build_features_pressure_index(self, builder, sample_match):
        """Test pressure index calculation."""
        # Close game - high pressure
        match_state = BasketballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_quarter=4,
            quarters_to_play=4,
            max_quarters=4,
            home_score=85,
            away_score=83,
            is_overtime=False,
            period_clock=120,
            shot_clock=0,
        )

        features = builder.build_features(
            match=sample_match,
            match_state=match_state,
        )

        # Close score should trigger high pressure
        assert features.home_pressure_index >= 0.5

    def test_to_dict(self, builder, sample_match, sample_match_state):
        """Test conversion to dictionary."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        feature_dict = features.to_dict()
        assert isinstance(feature_dict, dict)
        assert feature_dict["match_id"] == str(sample_match.id)
        assert feature_dict["home_team_id"] == str(sample_match.home_team_id)
        assert feature_dict["away_team_id"] == str(sample_match.away_team_id)

    def test_to_model_input(self, builder, sample_match, sample_match_state):
        """Test conversion to model input array."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        model_input = features.to_model_input()
        assert isinstance(model_input, list)
        assert len(model_input) == 35
        for val in model_input:
            assert isinstance(val, (int, float))

    def test_feature_count(self, builder, sample_match, sample_match_state):
        """Test that we have the expected number of features."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        model_input = features.to_model_input()
        # Should have 35 features
        assert len(model_input) == 35
