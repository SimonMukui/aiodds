"""Unit tests for model loader functionality."""

import pickle
from pathlib import Path

import pytest

from app.core.model_loader import BaselineModel, BaselineModelLoader, MockModel, Sport

# Project root is the backend directory where app/ lives
PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestModelLoader:
    """Test BaselineModelLoader class."""

    @pytest.fixture
    def loader(self):
        """Create a model loader instance."""
        return BaselineModelLoader(project_root=PROJECT_ROOT)

    def test_load_basketball_model(self, loader):
        """Test loading basketball model from pickle file."""
        model = loader.load_model(Sport.BASKETBALL, "v1")
        assert model is not None
        assert isinstance(model, BaselineModel)
        assert model.metadata.sport == "basketball"
        assert "home_win_prob" in model.predict_proba({})

    def test_load_cricket_model(self, loader):
        """Test loading cricket model from pickle file."""
        model = loader.load_model(Sport.CRICKET, "v1")
        assert model is not None
        assert isinstance(model, BaselineModel)
        assert model.metadata.sport == "cricket"
        assert "home_win_prob" in model.predict_proba({})

    def test_load_volleyball_model(self, loader):
        """Test loading volleyball model from pickle file."""
        model = loader.load_model(Sport.VOLLEYBALL, "v1")
        assert model is not None
        assert isinstance(model, BaselineModel)
        assert model.metadata.sport == "volleyball"
        assert "home_win_prob" in model.predict_proba({})

    def test_model_metadata(self, loader):
        """Test that loaded models have correct metadata."""
        for sport in [Sport.BASKETBALL, Sport.CRICKET, Sport.VOLLEYBALL]:
            model = loader.load_model(sport, "v1")
            assert model is not None, f"Failed to load {sport.value} model"
            assert model.metadata.sport == sport.value
            assert model.metadata.version == "v1"
            assert model.metadata.is_loaded is True
            assert model.metadata.feature_count > 0
            assert model.metadata.last_loaded_at is not None

    def test_load_soccer_model(self, loader):
        """Test loading soccer model from pickle file."""
        model = loader.load_model(Sport.SOCCER, "v1")
        assert model is not None
        assert isinstance(model, BaselineModel)
        assert model.metadata.sport == "soccer"
        assert "home_win_prob" in model.predict_proba({})

    def test_load_baseball_model(self, loader):
        """Test loading baseball model from pickle file."""
        model = loader.load_model(Sport.BASEBALL, "v1")
        assert model is not None
        assert isinstance(model, BaselineModel)
        assert model.metadata.sport == "baseball"
        assert "home_win_prob" in model.predict_proba({})


class TestModelFeatureCount:
    """Test that model feature counts match sport feature classes."""

    @pytest.fixture
    def loader(self):
        """Create a model loader instance."""
        return BaselineModelLoader(project_root=PROJECT_ROOT)

    def test_basketball_feature_count(self, loader):
        """Basketball model should have 35 features."""
        model = loader.load_model(Sport.BASKETBALL, "v1")
        assert model is not None
        assert model.metadata.feature_count == 35

    def test_cricket_feature_count(self, loader):
        """Cricket model should have 35 features."""
        model = loader.load_model(Sport.CRICKET, "v1")
        assert model is not None
        assert model.metadata.feature_count == 35

    def test_volleyball_feature_count(self, loader):
        """Volleyball model should have 56 features."""
        model = loader.load_model(Sport.VOLLEYBALL, "v1")
        assert model is not None
        assert model.metadata.feature_count == 56

    def test_soccer_feature_count(self, loader):
        """Soccer model should have 35 features."""
        model = loader.load_model(Sport.SOCCER, "v1")
        assert model is not None
        assert model.metadata.feature_count == 35

    def test_baseball_feature_count(self, loader):
        """Baseball model should have 51 features."""
        model = loader.load_model(Sport.BASEBALL, "v1")
        assert model is not None
        assert model.metadata.feature_count == 51


class TestModelPrediction:
    """Test model prediction functionality."""

    @pytest.fixture
    def loader(self):
        """Create a model loader instance."""
        return BaselineModelLoader(project_root=PROJECT_ROOT)

    def test_basketball_prediction(self, loader):
        """Test basketball model prediction returns valid probabilities."""
        model = loader.load_model(Sport.BASKETBALL, "v1")
        assert model is not None

        result = model.predict_proba({})
        assert "home_win_prob" in result
        assert "away_win_prob" in result
        assert 0.0 <= result["home_win_prob"] <= 1.0
        assert 0.0 <= result["away_win_prob"] <= 1.0
        # Probabilities should sum to 1
        assert result["home_win_prob"] + result["away_win_prob"] == pytest.approx(1.0, rel=1e-2)

    def test_cricket_prediction(self, loader):
        """Test cricket model prediction returns valid probabilities."""
        model = loader.load_model(Sport.CRICKET, "v1")
        assert model is not None

        result = model.predict_proba({})
        assert "home_win_prob" in result
        assert "away_win_prob" in result
        assert 0.0 <= result["home_win_prob"] <= 1.0
        assert 0.0 <= result["away_win_prob"] <= 1.0

    def test_volleyball_prediction(self, loader):
        """Test volleyball model prediction returns valid probabilities."""
        model = loader.load_model(Sport.VOLLEYBALL, "v1")
        assert model is not None

        result = model.predict_proba({})
        assert "home_win_prob" in result
        assert "away_win_prob" in result
        assert 0.0 <= result["home_win_prob"] <= 1.0
        assert 0.0 <= result["away_win_prob"] <= 1.0

    def test_prediction_with_features(self, loader):
        """Test prediction with specific feature values."""
        model = loader.load_model(Sport.BASKETBALL, "v1")
        assert model is not None

        # Create feature dict with all features
        features = dict.fromkeys(model.feature_names, 0.5)
        result = model.predict_proba(features)
        assert "home_win_prob" in result
        assert "away_win_prob" in result


class TestModelPickleDeserialization:
    """Test pickle deserialization with MockModel registration."""

    def test_pickle_loads_with_main_module_registration(self):
        """Test that pickle files can be loaded when MockModel is registered."""
        project_root = PROJECT_ROOT

        for sport in ["basketball", "cricket", "volleyball", "soccer", "baseball"]:
            pickle_file = project_root / "app" / "sports" / sport / "models" / f"{sport}_baseline_logistic" / "v1.pkl"
            if pickle_file.exists():
                # MockModel must be registered in sys.modules['__main__'] before loading
                # This is done in model_loader.py's module-level registration
                with open(pickle_file, "rb") as f:
                    model = pickle.load(f)

                assert isinstance(model, MockModel)
                assert model.sport == sport
                assert model.model_id == f"{sport}_baseline_logistic"
                assert model.feature_count > 0
                assert model.coef_ is not None
                assert model.intercept_ is not None

