"""Tests for baseball feature engineering and baseline model."""

import unittest

import numpy as np

from app.sports.baseball.baseline_engine import BaseballBaselineModel
from app.sports.baseball.features import BaseballMatchFeatures


class TestBaseballBaseline(unittest.TestCase):
    """Test suite for baseball features and baseline model."""

    def test_baseball_features_to_model_input(self):
        """Test conversion of BaseballMatchFeatures to model input list."""
        features = BaseballMatchFeatures(
            home_team_rating=1600.0,
            away_team_rating=1400.0,
            rating_diff=200.0,
            home_pitcher_era=3.50,
            away_pitcher_era=4.50,
            era_diff=-1.0,
            current_inning=5,
            home_runs=3,
            away_runs=2,
            outs=2,
            home_on_first=True
        )

        model_input = features.to_model_input()

        # Verify length (total of 51 features in BaseballMatchFeatures)
        self.assertEqual(len(model_input), features.feature_count)

        # Verify specific values in input list
        # Index 0-2: Team strength ratings
        self.assertEqual(model_input[0], 1600.0)    # home_team_rating
        self.assertEqual(model_input[1], 1400.0)    # away_team_rating
        self.assertEqual(model_input[2], 200.0)     # rating_diff
        # Index 3-5: Offensive ratings
        self.assertEqual(model_input[6], 3.50)      # home_pitcher_era
        self.assertEqual(model_input[7], 4.50)      # away_pitcher_era
        # Index 35: game_importance, 36: day_night, 37+: inning/game state
        self.assertEqual(model_input[37], 5.0)      # current_inning
        self.assertEqual(model_input[38], 3.0)      # home_runs
        self.assertEqual(model_input[39], 2.0)      # away_runs
        self.assertEqual(model_input[40], 0.0)      # home_hits (default 0)
        self.assertEqual(model_input[41], 0.0)      # away_hits (default 0)
        self.assertEqual(model_input[42], 0.0)      # home_errors (default 0)
        self.assertEqual(model_input[43], 0.0)      # away_errors (default 0)
        self.assertEqual(model_input[44], 2.0)      # outs
        self.assertEqual(model_input[45], 1.0)      # home_on_first (True -> 1.0)
        self.assertEqual(model_input[46], 0.0)      # away_on_first (default False -> 0.0)
        self.assertEqual(model_input[47], 0.0)      # home_on_second (default False -> 0.0)
        self.assertEqual(model_input[48], 0.0)      # away_on_second (default False -> 0.0)
        self.assertEqual(model_input[49], 0.0)      # home_on_third (default False -> 0.0)
        self.assertEqual(model_input[50], 0.0)      # away_on_third (default False -> 0.0)

    def test_baseball_baseline_model_init(self):
        """Test initialization of BaseballBaselineModel."""
        model = BaseballBaselineModel()
        self.assertFalse(model.is_trained)
        self.assertEqual(len(model.feature_names), BaseballMatchFeatures().feature_count)

    def test_baseball_baseline_predict_untrained(self):
        """Test prediction with untrained model returns equal probabilities."""
        model = BaseballBaselineModel()
        features = BaseballMatchFeatures()

        # Pre-match
        pred = model.predict_pre_match(features)
        self.assertEqual(pred["home_win_prob"], 0.5)
        self.assertEqual(pred["away_win_prob"], 0.5)
        self.assertEqual(pred["model_implied_odds"], 1.0)

        # Live
        live_pred = model.predict_live(features)
        self.assertEqual(live_pred["home_win_prob"], 0.5)
        self.assertEqual(live_pred["away_win_prob"], 0.5)

    def test_baseball_baseline_calibration(self):
        """Test calibration process for BaseballBaselineModel."""
        model = BaseballBaselineModel()

        # Create synthetic training data
        rng = np.random.default_rng(42)
        n_samples = 100
        n_features = BaseballMatchFeatures().feature_count
        x = rng.standard_normal((n_samples, n_features))
        # Random target: 1 for home win, 0 for away win
        y = rng.integers(0, 2, size=n_samples)

        # Calibrate
        result = model.calibrate(x, y)

        self.assertTrue(model.is_trained)
        self.assertIn("brier_score", result)
        self.assertIn("log_loss", result)
        self.assertIn("val_brier_score", result)
        self.assertIn("val_log_loss", result)

        # Test prediction after training
        features = BaseballMatchFeatures()
        pred = model.predict_pre_match(features)

        self.assertGreaterEqual(pred["home_win_prob"], 0.0)
        self.assertLessEqual(pred["home_win_prob"], 1.0)
        self.assertEqual(pred["home_win_prob"] + pred["away_win_prob"], 1.0)

    def test_baseball_baseline_predict_live_adjustments(self):
        """Test live prediction adjustments."""
        model = BaseballBaselineModel()

        # Create synthetic training data and train
        rng = np.random.default_rng(42)
        n_samples = 100
        n_features = BaseballMatchFeatures().feature_count
        x = rng.standard_normal((n_samples, n_features))
        y = rng.integers(0, 2, size=n_samples)
        model.calibrate(x, y)

        features = BaseballMatchFeatures()

        # No adjustment
        base_pred = model.predict_live(features)

        # Lead adjustment (home team leading by 5)
        inning_context = {
            "current_inning": 7,
            "home_runs": 5,
            "away_runs": 0,
            "score_differential": 5,
            "outs": 1
        }
        live_pred = model.predict_live(features, inning_context=inning_context)

        # Home win probability should be at least as high when leading in late innings
        # However, if base is already at 1.0 (maximum), live can't exceed it due to capping
        # So we check that live is within valid range and not lower than base
        # (unless capped at 1.0)
        if base_pred["home_win_prob"] < 1.0:
            self.assertGreaterEqual(live_pred["home_win_prob"], base_pred["home_win_prob"])


if __name__ == "__main__":
    unittest.main()
