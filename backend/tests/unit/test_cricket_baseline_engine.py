"""Comprehensive unit tests for cricket baseline model engine.

Tests cover CricketBaselineModel predict_pre_match, predict_live,
calibrate, and registration.
"""

from __future__ import annotations

import pytest
import numpy as np
from unittest.mock import MagicMock, AsyncMock

from app.analysis.cricket.baseline_engine import (
    CricketBaselineModel,
    register_cricket_baseline_model,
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
    loader.predict.return_value = {"home_win_prob": 0.55}
    loader._models = {}
    return loader


class TestCricketBaselineModelInitialization:
    """Tests for CricketBaselineModel initialization."""

    def test_initialization(self, mock_session_getter, mock_model_loader) -> None:
        """Test model initializes correctly."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        assert model.sport_code == SportCode.CRICKET
        assert model._session_getter == mock_session_getter
        assert model._model_loader == mock_model_loader

    def test_get_feature_names(self, mock_session_getter, mock_model_loader) -> None:
        """Test get_feature_names returns names from loader."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        feature_names = model.get_feature_names()
        assert len(feature_names) == 35
        assert feature_names[0] == "f0"
        mock_model_loader.load_model.assert_called_with(Sport.CRICKET, "v1")


@pytest.mark.asyncio
class TestCricketBaselineModelPredictions:
    """Tests for CricketBaselineModel prediction methods."""

    async def test_predict_pre_match_success(self, mock_session_getter, mock_model_loader) -> None:
        """Test successful pre-match prediction."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        features = {"feat1": 1.0}
        result = await model.predict_pre_match("test-match", features)

        assert result["home_win_prob"] == pytest.approx(0.55)
        assert result["away_win_prob"] == pytest.approx(0.45)
        assert result["match_id"] == "test-match"
        assert result["model_type"] == "baseline_logistic"
        mock_model_loader.predict.assert_called_with(Sport.CRICKET, features, "v1")

    async def test_predict_pre_match_failure(self, mock_session_getter, mock_model_loader) -> None:
        """Test pre-match prediction when model fails to load."""
        mock_model_loader.load_model.return_value = None
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)

        result = await model.predict_pre_match("test-match", {})
        assert result["home_win_prob"] == 0.5
        assert "error" in result

    async def test_predict_live(self, mock_session_getter, mock_model_loader) -> None:
        """Test live prediction."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        current_state = {"score": "150/2", "overs": 20.0}
        features = {"feat1": 1.0}

        result = await model.predict_live("test-match", current_state, features)
        assert result["home_win_prob"] == pytest.approx(0.55)
        assert result["live_state"] == current_state
        assert result["method"] == "baseline_simple"

    async def test_process_pre_match(self, mock_session_getter, mock_model_loader) -> None:
        """Test process_pre_match (stub)."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        result = await model.process_pre_match("test-match")
        assert result["home_win_prob"] == 0.5
        assert result["match_id"] == "test-match"


@pytest.mark.asyncio
class TestCricketBaselineModelCalibration:
    """Tests for CricketBaselineModel.calibrate."""

    async def test_calibrate_success(self, mock_session_getter, mock_model_loader) -> None:
        """Test model calibration with synthetic data."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)

        predictions = [
            {"home_win_prob": 0.6},
            {"home_win_prob": 0.4}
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
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        result = await model.calibrate([], [])
        assert result["n_predictions"] == 0
        assert result["brier_score"] == 0.0

    async def test_calibrate_mismatch(self, mock_session_getter, mock_model_loader) -> None:
        """Test calibration with length mismatch."""
        model = CricketBaselineModel(mock_session_getter, mock_model_loader)
        with pytest.raises(ValueError, match="Length mismatch"):
            await model.calibrate([{}], [])


def test_register_cricket_baseline_model(mock_session_getter, mock_model_loader) -> None:
    """Test registration function."""
    from app.core.sport_registry import get_registry

    # Registration
    model = register_cricket_baseline_model(mock_session_getter, mock_model_loader)
    assert isinstance(model, CricketBaselineModel)

    registry = get_registry()
    assert registry.get_model(SportCode.CRICKET) == model
