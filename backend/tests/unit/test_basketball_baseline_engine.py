"""Comprehensive unit tests for basketball baseline model engine.

Tests cover BasketballBaselineModel predict_pre_match, predict_live,
calibrate, and registration.
"""

from __future__ import annotations

import pytest
import numpy as np
from unittest.mock import MagicMock, AsyncMock

from app.analysis.basketball.baseline_engine import (
    BasketballBaselineModel,
    register_basketball_baseline_model,
)
from app.core.model_loader import Sport
from app.core.sport_registry import SportCode


@pytest.fixture
def mock_session_getter():
    """Mock session getter."""
    async def _getter():
        yield AsyncMock()
    return _getter


@pytest.fixture
def mock_model_loader():
    """Mock BaselineModelLoader."""
    loader = MagicMock()
    loader.load_model.return_value = MagicMock(feature_names=[f"f{i}" for i in range(35)])
    loader.predict.return_value = {"home_win_prob": 0.6}
    loader._models = {}
    return loader


class TestBasketballBaselineModelInitialization:
    """Tests for BasketballBaselineModel initialization."""

    def test_initialization(self, mock_session_getter, mock_model_loader) -> None:
        """Test model initializes correctly."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        assert model.sport_code == SportCode.BASKETBALL
        assert model._session_getter == mock_session_getter
        assert model._model_loader == mock_model_loader

    def test_get_feature_names(self, mock_session_getter, mock_model_loader) -> None:
        """Test get_feature_names returns names from loader."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        feature_names = model.get_feature_names()
        assert len(feature_names) == 35
        assert feature_names[0] == "f0"
        mock_model_loader.load_model.assert_called_with(Sport.BASKETBALL, "v1")


@pytest.mark.asyncio
class TestBasketballBaselineModelPredictions:
    """Tests for BasketballBaselineModel prediction methods."""

    async def test_predict_pre_match_success(self, mock_session_getter, mock_model_loader) -> None:
        """Test successful pre-match prediction."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        features = {"feat1": 1.0}
        result = await model.predict_pre_match("test-match", features)

        assert result["home_win_prob"] == pytest.approx(0.6)
        assert result["away_win_prob"] == pytest.approx(0.4)
        assert result["match_id"] == "test-match"
        assert result["model_type"] == "baseline_logistic"
        mock_model_loader.predict.assert_called_with(Sport.BASKETBALL, features, "v1")

    async def test_predict_pre_match_failure(self, mock_session_getter, mock_model_loader) -> None:
        """Test pre-match prediction when model fails to load."""
        mock_model_loader.load_model.return_value = None
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)

        result = await model.predict_pre_match("test-match", {})
        assert result["home_win_prob"] == 0.5
        assert "error" in result

    async def test_predict_live(self, mock_session_getter, mock_model_loader) -> None:
        """Test live prediction."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        current_state = {"score": "10-5"}
        features = {"feat1": 1.0}

        result = await model.predict_live("test-match", current_state, features)
        assert result["home_win_prob"] == 0.6
        assert result["live_state"] == current_state
        assert result["method"] == "baseline_simple"

    async def test_process_pre_match(self, mock_session_getter, mock_model_loader) -> None:
        """Test process_pre_match (stub)."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        result = await model.process_pre_match("test-match")
        assert result["home_win_prob"] == 0.5
        assert result["match_id"] == "test-match"


@pytest.mark.asyncio
class TestBasketballBaselineModelCalibration:
    """Tests for BasketballBaselineModel.calibrate."""

    async def test_calibrate_success(self, mock_session_getter, mock_model_loader) -> None:
        """Test model calibration with synthetic data."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)

        predictions = [
            {"home_win_prob": 0.7},
            {"home_win_prob": 0.3}
        ]
        outcomes = [
            {"winner": "home"},
            {"winner": "away"}
        ]

        result = await model.calibrate(predictions, outcomes)
        assert "brier_score" in result
        assert "log_loss" in result
        assert result["n_predictions"] == 2
        assert len(model._calibration_data["predictions"]) == 2

    async def test_calibrate_empty(self, mock_session_getter, mock_model_loader) -> None:
        """Test calibration with empty lists."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        result = await model.calibrate([], [])
        assert result["n_predictions"] == 0
        assert result["brier_score"] == 0.0

    async def test_calibrate_mismatch(self, mock_session_getter, mock_model_loader) -> None:
        """Test calibration with length mismatch."""
        model = BasketballBaselineModel(mock_session_getter, mock_model_loader)
        with pytest.raises(ValueError, match="Length mismatch"):
            await model.calibrate([{}], [])


def test_register_basketball_baseline_model(mock_session_getter, mock_model_loader) -> None:
    """Test registration function."""
    from app.core.sport_registry import get_registry

    # Registration might already have happened, but calling it again should be fine
    model = register_basketball_baseline_model(mock_session_getter, mock_model_loader)
    assert isinstance(model, BasketballBaselineModel)

    registry = get_registry()
    assert registry.get_model(SportCode.BASKETBALL) == model
