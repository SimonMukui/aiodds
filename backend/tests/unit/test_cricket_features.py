"""Unit tests for cricket feature engineering."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.models.match import Match
from app.models.cricket import CricketMatchState, CricketTeamRating, CricketInningsBreakdown
from app.sports.cricket.features import CricketFeatureBuilder, CricketMatchFeatures


class TestCricketMatchFeatures:
    """Test CricketMatchFeatures dataclass."""

    def test_default_values(self):
        """Test default values for all features."""
        features = CricketMatchFeatures(
            match_id=uuid4(),
            batting_team_id=uuid4(),
            bowling_team_id=uuid4(),
        )

        # Check defaults
        assert features.home_team_rating_overall == 1500.0
        assert features.away_team_rating_overall == 1500.0
        assert features.rating_diff_overall == 0.0
        assert features.overs_completed == 0.0
        assert features.overs_remaining == 0.0
        assert features.batting_score == 0
        assert features.bowling_score == 0
        assert features.current_run_rate == 0.0

    def test_custom_values(self):
        """Test custom feature values."""
        features = CricketMatchFeatures(
            match_id=uuid4(),
            batting_team_id=uuid4(),
            bowling_team_id=uuid4(),
            home_team_rating_overall=1650.0,
            away_team_rating_overall=1550.0,
            rating_diff_overall=100.0,
            overs_completed=15.3,
            batting_score=145,
            bowling_score=120,
            current_run_rate=8.5,
        )

        assert features.rating_diff_overall == 100.0
        assert features.overs_completed == 15.3
        assert features.batting_score == 145

    def test_format_encoding(self):
        """Test that format types are encoded correctly."""
        for format_type, expected_encoding in [("T20", 0.0), ("test", 1.0), ("one_day", 2.0), ("T10", 3.0)]:
            features = CricketMatchFeatures(
                match_id=uuid4(),
                batting_team_id=uuid4(),
                bowling_team_id=uuid4(),
                format_type=format_type,
            )
            model_input = features.to_model_input()
            assert model_input[0] == expected_encoding

    def test_to_dict(self):
        """Test conversion to dictionary."""
        features = CricketMatchFeatures(
            match_id=uuid4(),
            batting_team_id=uuid4(),
            bowling_team_id=uuid4(),
        )

        feature_dict = features.to_dict()
        assert isinstance(feature_dict, dict)
        assert "match_id" in feature_dict
        assert "batting_team_id" in feature_dict
        assert "bowling_team_id" in feature_dict

    def test_to_model_input(self):
        """Test conversion to model input array."""
        features = CricketMatchFeatures(
            match_id=uuid4(),
            batting_team_id=uuid4(),
            bowling_team_id=uuid4(),
        )

        model_input = features.to_model_input()
        assert isinstance(model_input, list)
        assert len(model_input) == 35
        for val in model_input:
            assert isinstance(val, (int, float))


class TestCricketFeatureBuilder:
    """Test CricketFeatureBuilder class."""

    @pytest.fixture
    def builder(self):
        """Create a feature builder instance."""
        return CricketFeatureBuilder()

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
            match_format="t20",
            scheduled_start=datetime.now(UTC) - timedelta(hours=1),
            actual_start=datetime.now(UTC) - timedelta(minutes=120),
            current_period=1,
            home_score=145,
            away_score=120,
        )

    @pytest.fixture
    def sample_match_state(self, sample_match):
        """Create a sample match state."""
        return CricketMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            innings_number=1,
            current_format="T20",
            batting_team_id=sample_match.home_team_id,
            bowling_team_id=sample_match.away_team_id,
            batting_score=145,
            batting_wickets=4,
            bowling_score=120,
            bowling_wickets=6,
            overs_completed=15.3,
            overs_remaining=4.2,
            run_rate=8.33,
            required_run_rate=6.5,
        )

    @pytest.fixture
    def sample_batting_rating(self, sample_match):
        """Create a sample batting team rating."""
        return CricketTeamRating(
            id=uuid4(),
            team_id=sample_match.home_team_id,
            competition_id=sample_match.competition_id,
            season="2024",
            format_type="T20",
            overall_rating=1650.0,
            batting_rating=1680.0,
            bowling_rating=1620.0,
            home_rating=1660.0,
            away_rating=1640.0,
            first_innings_rating=1670.0,
            second_innings_rating=1630.0,
            form_rating=1655.0,
            matches_analyzed=20,
            rating_confidence=0.85,
        )

    @pytest.fixture
    def sample_bowling_rating(self, sample_match):
        """Create a sample bowling team rating."""
        return CricketTeamRating(
            id=uuid4(),
            team_id=sample_match.away_team_id,
            competition_id=sample_match.competition_id,
            season="2024",
            format_type="T20",
            overall_rating=1550.0,
            batting_rating=1520.0,
            bowling_rating=1580.0,
            home_rating=1540.0,
            away_rating=1560.0,
            first_innings_rating=1530.0,
            second_innings_rating=1570.0,
            form_rating=1545.0,
            matches_analyzed=18,
            rating_confidence=0.80,
        )

    @pytest.fixture
    def sample_innings_breakdown(self, sample_match):
        """Create sample innings breakdown."""
        return [
            CricketInningsBreakdown(
                id=uuid4(),
                innings_id=uuid4(),
                batsman_id=uuid4(),
                bowler_id=uuid4(),
                runs_scored=45,
                balls_faced=30,
                balls_bowled=12,
                fours=5,
                sixes=2,
                wickets_taken=1,
                overs_bowled=12.0,
            ),
            CricketInningsBreakdown(
                id=uuid4(),
                innings_id=uuid4(),
                batsman_id=uuid4(),
                bowler_id=uuid4(),
                runs_scored=38,
                balls_faced=25,
                balls_bowled=10,
                fours=4,
                sixes=1,
                wickets_taken=0,
                overs_bowled=10.0,
            ),
        ]

    def test_build_features_minimal(self, builder, sample_match, sample_match_state):
        """Test building features with minimal data."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        assert features.match_id == sample_match.id
        assert features.batting_team_id == sample_match.home_team_id
        assert features.bowling_team_id == sample_match.away_team_id
        assert features.innings_number == 1
        assert features.batting_score == 145
        assert features.overs_completed == 15.3

    def test_build_features_with_ratings(
        self, builder, sample_match, sample_match_state, sample_batting_rating, sample_bowling_rating
    ):
        """Test building features with team ratings."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
            batting_rating=sample_batting_rating,
            bowling_rating=sample_bowling_rating,
        )

        assert features.home_team_rating_overall == 1650.0
        assert features.away_team_rating_overall == 1550.0
        assert features.rating_diff_overall == 100.0
        assert features.batting_first_innings_rating == 1670.0
        assert features.bowling_first_innings_rating == 1530.0

    def test_build_features_with_innings_breakdown(
        self, builder, sample_match, sample_match_state, sample_innings_breakdown
    ):
        """Test building features with innings breakdown."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
            innings_breakdown=sample_innings_breakdown,
        )

        # Events analyzed should be set from breakdown length
        assert features.events_analyzed == 2

    def test_build_features_format_type(self, builder, sample_match):
        """Test format type handling."""
        # Create a test state with T10 format
        match_state = CricketMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            innings_number=1,
            current_format="T10",
            batting_team_id=sample_match.home_team_id,
            bowling_team_id=sample_match.away_team_id,
        )

        features = builder.build_features(
            match=sample_match,
            match_state=match_state,
        )

        assert features.format_type == "T10"

    def test_build_features_pressure_death_overs(self, builder, sample_match):
        """Test pressure calculation in death overs."""
        match_state = CricketMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            innings_number=1,
            current_format="T20",
            batting_team_id=sample_match.home_team_id,
            bowling_team_id=sample_match.away_team_id,
            batting_score=145,
            batting_wickets=4,
            overs_completed=18.2,  # Death overs
            overs_remaining=1.3,
            run_rate=8.5,
            required_run_rate=8.2,
        )

        features = builder.build_features(
            match=sample_match,
            match_state=match_state,
        )

        # Death overs should create pressure
        assert features.pressure_index > 0

    def test_build_features_pressure_close_match(self, builder, sample_match):
        """Test pressure calculation in close match."""
        match_state = CricketMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            innings_number=1,
            current_format="T20",
            batting_team_id=sample_match.home_team_id,
            bowling_team_id=sample_match.away_team_id,
            batting_score=152,
            batting_wickets=6,
            overs_completed=19.4,  # Near end
            overs_remaining=0.6,
            run_rate=7.5,
            required_run_rate=7.4,  # Very close
        )

        features = builder.build_features(
            match=sample_match,
            match_state=match_state,
        )

        # Close match at end should have high pressure
        assert features.pressure_index >= 0.5

    def test_to_dict(self, builder, sample_match, sample_match_state):
        """Test conversion to dictionary."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        feature_dict = features.to_dict()
        assert isinstance(feature_dict, dict)
        assert feature_dict["match_id"] == str(sample_match.id)
        assert "batting_score" in feature_dict
        assert "current_run_rate" in feature_dict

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

    def test_run_rate_diff_calculation(self, builder, sample_match, sample_match_state):
        """Test run rate difference calculation."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        # run_rate_diff = current_run_rate - required_run_rate
        expected_diff = 8.33 - 6.5
        assert features.run_rate_diff == pytest.approx(expected_diff, abs=0.1)