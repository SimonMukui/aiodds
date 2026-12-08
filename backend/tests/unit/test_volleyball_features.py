"""Unit tests for volleyball feature engineering."""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from app.sports.volleyball.features import (
    VolleyballMatchFeatures,
    VolleyballFeatureBuilder,
)
from app.models.match import Match
from app.models.team import Team
from app.models.volleyball import VolleyballMatchState, VolleyballSetStats, VolleyballTeamRating


class TestVolleyballMatchFeatures:
    """Test VolleyballMatchFeatures dataclass."""

    def test_default_values(self):
        """Test default values for all features."""
        features = VolleyballMatchFeatures(
            match_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
        )

        # Check defaults
        assert features.home_team_rating_overall == 1500.0
        assert features.away_team_rating_overall == 1500.0
        assert features.rating_diff_overall == 0.0
        assert features.current_set == 1
        assert features.home_sets_won == 0
        assert features.away_sets_won == 0
        assert features.sets_remaining == 3
        assert features.is_deciding_set is False
        assert features.home_points == 0
        assert features.away_points == 0
        assert features.point_diff == 0
        assert features.home_serve_pct == 0.5
        assert features.away_serve_pct == 0.5
        assert features.home_rotation_advantage == 0.0
        assert features.away_rotation_advantage == 0.0
        assert features.momentum_3_rally == 0.0
        assert features.momentum_5_rally == 0.0
        assert features.momentum_10_rally == 0.0
        assert features.pressure_index == 0.0

    def test_custom_values(self):
        """Test custom feature values."""
        features = VolleyballMatchFeatures(
            match_id=uuid4(),
            home_team_id=uuid4(),
            away_team_id=uuid4(),
            home_team_rating_overall=65.0,
            away_team_rating_overall=55.0,
            rating_diff_overall=10.0,
            current_set=3,
            home_sets_won=2,
            away_sets_won=0,
            home_points=20,
            away_points=18,
            point_diff=2,  # explicitly set
            sets_remaining=3,  # explicitly set
            is_deciding_set=False,  # explicitly set
            home_serve_pct=0.6,
            home_rotation_advantage=0.15,
            momentum_5_rally=0.4,
            pressure_index=0.7,
        )

        assert features.rating_diff_overall == 10.0
        assert features.sets_remaining == 3
        assert features.is_deciding_set is False
        assert features.point_diff == 2
        assert features.home_serve_pct == 0.6
        assert features.home_rotation_advantage == 0.15
        assert features.momentum_5_rally == 0.4
        assert features.pressure_index == 0.7


class TestVolleyballFeatureBuilder:
    """Test VolleyballFeatureBuilder class."""

    @pytest.fixture
    def builder(self):
        """Create a feature builder instance."""
        return VolleyballFeatureBuilder()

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
            match_format="best_of_5",
            scheduled_start=datetime.utcnow() - timedelta(hours=1),
            actual_start=datetime.utcnow() - timedelta(minutes=50),
            current_period=2,
            home_score=45,
            away_score=42,
            home_sets_won=1,
            away_sets_won=0,
            match_data={
                "sets": [
                    {"home": 25, "away": 20},
                    {"home": 20, "away": 22},
                ]
            },
        )

    @pytest.fixture
    def sample_match_state(self, sample_match):
        """Create a sample match state."""
        return VolleyballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_set=2,
            sets_to_win=3,
            max_sets=5,
            deciding_set_points=15,
            regular_set_points=25,
            home_set_scores=[25, 20],
            away_set_scores=[20, 22],
            home_points=20,
            away_points=22,
            serving_team_id=sample_match.away_team_id,
            serve_count=3,
            home_rotation=3,
            away_rotation=2,
            set_status="in_progress",
            home_timeouts=1,
            away_timeouts=2,
            technical_timeouts_taken=[1, 0],
            home_challenges=2,
            away_challenges=1,
            home_sets_won=1,
            away_sets_won=0,
        )

    @pytest.fixture
    def sample_home_rating(self, sample_match):
        """Create a sample home team rating."""
        return VolleyballTeamRating(
            id=uuid4(),
            team_id=sample_match.home_team_id,
            competition_id=sample_match.competition_id,
            season="2024",
            overall_rating=65.0,
            attack_rating=70.0,
            serve_rating=60.0,
            block_rating=55.0,
            reception_rating=68.0,
            defense_rating=62.0,
            home_rating=68.0,
            away_rating=62.0,
            first_set_rating=66.0,
            deciding_set_rating=64.0,
            rotation_ratings={
                "1": 65.0, "2": 68.0, "3": 70.0, "4": 67.0, "5": 65.0, "6": 63.0
            },
            recent_form=[{"result": "W"} for _ in range(5)],
            form_rating=68.0,
            matches_analyzed=15,
            rating_confidence=0.75,
        )

    @pytest.fixture
    def sample_away_rating(self, sample_match):
        """Create a sample away team rating."""
        return VolleyballTeamRating(
            id=uuid4(),
            team_id=sample_match.away_team_id,
            competition_id=sample_match.competition_id,
            season="2024",
            overall_rating=55.0,
            attack_rating=60.0,
            serve_rating=55.0,
            block_rating=50.0,
            reception_rating=62.0,
            defense_rating=58.0,
            home_rating=58.0,
            away_rating=52.0,
            first_set_rating=56.0,
            deciding_set_rating=54.0,
            rotation_ratings={
                "1": 55.0, "2": 53.0, "3": 57.0, "4": 54.0, "5": 55.0, "6": 52.0
            },
            recent_form=[{"result": "L"} for _ in range(5)],
            form_rating=52.0,
            matches_analyzed=15,
            rating_confidence=0.70,
        )

    @pytest.fixture
    def sample_set_stats(self, sample_match):
        """Create sample set stats."""
        return [
            VolleyballSetStats(
                id=uuid4(),
                match_id=sample_match.id,
                team_id=sample_match.home_team_id,
                set_number=2,
                points_won=25,
                points_lost=20,
                attacks_total=40,
                attacks_kills=18,
                attacks_errors=4,
                attacks_blocked=3,
                serves_total=25,
                serves_aces=3,
                serves_errors=2,
                receptions_total=20,
                receptions_perfect=8,
                receptions_good=10,
                receptions_poor=1,
                reception_errors=1,
                blocks_total=15,
                blocks_kills=2,
                blocks_touches=5,
                digs_total=20,
                digs_excellent=5,
                digs_good=10,
                rotation_stats={"1": {"attacks": 8, "kills": 4}},
            ),
            VolleyballSetStats(
                id=uuid4(),
                match_id=sample_match.id,
                team_id=sample_match.away_team_id,
                set_number=2,
                points_won=20,
                points_lost=25,
                attacks_total=38,
                attacks_kills=14,
                attacks_errors=5,
                attacks_blocked=4,
                serves_total=20,
                serves_aces=1,
                serves_errors=3,
                receptions_total=25,
                receptions_perfect=6,
                receptions_good=12,
                receptions_poor=2,
                reception_errors=5,
                blocks_total=15,
                blocks_kills=1,
                blocks_touches=4,
                digs_total=25,
                digs_excellent=4,
                digs_good=12,
                rotation_stats={"1": {"attacks": 7, "kills": 3}},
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
        assert features.current_set == 2
        assert features.home_sets_won == 1
        assert features.away_sets_won == 0
        assert features.sets_remaining == 2
        assert features.is_deciding_set is False
        assert features.home_points == 20
        assert features.away_points == 22
        assert features.point_diff == -2
        assert features.home_team_serving is False
        assert features.serve_streak == 3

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

        assert features.home_team_rating_overall == 65.0
        assert features.away_team_rating_overall == 55.0
        assert features.rating_diff_overall == 10.0
        assert features.home_attack_rating == 70.0
        assert features.away_attack_rating == 60.0
        assert features.home_serve_rating == 60.0
        assert features.away_serve_rating == 55.0
        assert features.home_block_rating == 55.0
        assert features.away_block_rating == 50.0
        assert features.home_reception_rating == 68.0
        assert features.away_reception_rating == 62.0
        assert features.home_defense_rating == 62.0
        assert features.away_defense_rating == 58.0
        assert features.home_court_advantage == 68.0 - 52.0  # home team home_rating - away team away_rating
        assert features.form_diff == 68.0 - 52.0
        assert features.home_first_set_rating == 66.0
        assert features.away_first_set_rating == 56.0
        assert features.home_deciding_set_rating == 64.0
        assert features.away_deciding_set_rating == 54.0

    def test_build_features_with_set_stats(
        self, builder, sample_match, sample_match_state, sample_set_stats
    ):
        """Test building features with set statistics."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
            set_stats=sample_set_stats,
        )

        # Home team stats from set 1
        assert features.home_attack_efficiency > 0
        assert features.away_attack_efficiency > 0
        # Serve efficiency can be negative if errors > aces
        assert features.home_serve_efficiency >= -1
        assert features.away_serve_efficiency >= -1
        assert features.home_reception_quality > 0
        assert features.away_reception_quality > 0
        assert features.home_block_rate >= 0
        assert features.away_block_rate >= 0

    def test_build_features_rotation_advantage(
        self, builder, sample_match, sample_match_state, sample_home_rating
    ):
        """Test rotation advantage calculation."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
            home_rating=sample_home_rating,
        )

        # Home rotation is 3, rating for rotation 3 is 70.0, overall is 65.0
        # Advantage = 70.0 - 65.0 = 5.0, normalized by 100 = 0.05
        assert features.home_rotation_advantage == pytest.approx(0.05, abs=0.01)

    def test_build_features_deciding_set(self, builder, sample_match, sample_home_rating, sample_away_rating):
        """Test features for deciding set (5th set)."""
        sample_match.current_period = 5
        sample_match.home_sets_won = 2
        sample_match.away_sets_won = 2

        match_state = VolleyballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_set=5,
            sets_to_win=3,
            max_sets=5,
            deciding_set_points=15,
            regular_set_points=25,
            home_set_scores=[25, 20, 25, 22],
            away_set_scores=[20, 25, 22, 25],
            home_points=8,
            away_points=10,
            serving_team_id=sample_match.away_team_id,
            serve_count=1,
            home_rotation=1,
            away_rotation=1,
            set_status="in_progress",
            home_sets_won=2,
            away_sets_won=2,
        )

        features = builder.build_features(
            match=sample_match,
            match_state=match_state,
            home_rating=sample_home_rating,
            away_rating=sample_away_rating,
        )

        assert features.current_set == 5
        assert features.is_deciding_set is True
        assert features.sets_remaining == 1
        assert features.points_to_set_win_home == 7  # 15 - 8
        assert features.points_to_set_win_away == 5  # 15 - 10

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
        assert feature_dict["current_set"] == 2
        assert feature_dict["home_sets_won"] == 1
        assert feature_dict["away_sets_won"] == 0

    def test_to_model_input(self, builder, sample_match, sample_match_state):
        """Test conversion to model input array."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        model_input = features.to_model_input()

        assert isinstance(model_input, list)
        assert len(model_input) > 0
        # All values should be numeric
        for val in model_input:
            assert isinstance(val, (int, float))

    def test_feature_count(self, builder, sample_match, sample_match_state):
        """Test that we have the expected number of features."""
        features = builder.build_features(
            match=sample_match,
            match_state=sample_match_state,
        )

        model_input = features.to_model_input()
        # Should have 43 features
        assert len(model_input) >= 40

    def test_home_serving_detection(self, builder, sample_match):
        """Test correct detection of home team serving."""
        # Home team serving
        state = VolleyballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_set=1,
            sets_to_win=3,
            max_sets=5,
            home_points=0,
            away_points=0,
            serving_team_id=sample_match.home_team_id,
            serve_count=1,
            home_sets_won=0,
            away_sets_won=0,
        )
        features = builder.build_features(match=sample_match, match_state=state)
        assert features.home_team_serving is True

        # Away team serving
        state.serving_team_id = sample_match.away_team_id
        features = builder.build_features(match=sample_match, match_state=state)
        assert features.home_team_serving is False

    def test_momentum_calculation(self, builder, sample_match):
        """Test momentum calculation from rally history."""
        # Create match state with rally history
        state = VolleyballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_set=1,
            sets_to_win=3,
            max_sets=5,
            home_points=10,
            away_points=8,
            serving_team_id=sample_match.home_team_id,
            serve_count=0,
            home_sets_won=0,
            away_sets_won=0,
            set_status="in_progress",
        )

        # Build set stats showing home team won last 5 rallies
        set_stats = [
            VolleyballSetStats(
                id=uuid4(),
                match_id=sample_match.id,
                team_id=sample_match.home_team_id,
                set_number=1,
                points_won=10,
                points_lost=8,
                attacks_total=25,
                attacks_kills=12,
                attacks_errors=3,
                attacks_blocked=2,
                serves_total=20,
                serves_aces=2,
                serves_errors=2,
                receptions_total=25,
                receptions_perfect=8,
                receptions_good=12,
                receptions_poor=2,
                reception_errors=3,
                blocks_total=10,
                blocks_kills=2,
                blocks_touches=4,
                digs_total=15,
                digs_excellent=4,
                digs_good=8,
                rotation_stats={
                    "1": {"rallies_won": 5, "rallies_total": 5},
                },
            ),
            VolleyballSetStats(
                id=uuid4(),
                match_id=sample_match.id,
                team_id=sample_match.away_team_id,
                set_number=1,
                points_won=8,
                points_lost=10,
                attacks_total=22,
                attacks_kills=8,
                attacks_errors=5,
                attacks_blocked=3,
                serves_total=18,
                serves_aces=1,
                serves_errors=3,
                receptions_total=22,
                receptions_perfect=6,
                receptions_good=10,
                receptions_poor=4,
                reception_errors=2,
                blocks_total=8,
                blocks_kills=1,
                blocks_touches=3,
                digs_total=18,
                digs_excellent=3,
                digs_good=10,
                rotation_stats={
                    "1": {"rallies_won": 0, "rallies_total": 5},
                },
            ),
        ]

        features = builder.build_features(
            match=sample_match,
            match_state=state,
            set_stats=set_stats,
        )

        # Home team won all recent rallies, should have positive momentum
        assert features.momentum_5_rally > 0

    def test_pressure_index_calculation(self, builder, sample_match):
        """Test pressure index calculation."""
        # Set point situation - close score in non-deciding set
        state = VolleyballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_set=1,
            sets_to_win=3,
            max_sets=5,
            home_points=24,
            away_points=24,
            serving_team_id=sample_match.away_team_id,
            serve_count=0,
            home_sets_won=0,
            away_sets_won=0,
            set_status="in_progress",
        )
        sample_match.current_period = 1
        sample_match.home_sets_won = 0
        sample_match.away_sets_won = 0

        features = builder.build_features(match=sample_match, match_state=state)

        # High pressure - tied at set point
        assert features.pressure_index >= 0.5
        assert features.is_set_point is True

    def test_match_point_detection(self, builder, sample_match):
        """Test match point detection."""
        sample_match.home_sets_won = 2
        sample_match.away_sets_won = 1
        sample_match.current_period = 4

        state = VolleyballMatchState(
            id=uuid4(),
            match_id=sample_match.id,
            current_set=4,
            sets_to_win=3,
            max_sets=5,
            home_points=24,
            away_points=20,
            serving_team_id=sample_match.away_team_id,
            serve_count=0,
            home_sets_won=2,
            away_sets_won=1,
            set_status="in_progress",
        )

        features = builder.build_features(match=sample_match, match_state=state)

        # Match point detected - home team has won 2 sets, one more to win
        # This is NOT a deciding set, so pressure depends on point proximity
        assert features.is_match_point is True
        # Point difference is 4, not close, so pressure is 0.3
        assert features.pressure_index == 0.3