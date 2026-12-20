import sys
import uuid
from uuid import uuid4
sys.path.insert(0, r"c:\Users\Pace\Documents\AIOdds\backend")

from app.sports.tennis.features import TennisMatchFeatures, TennisFeatureBuilder
from app.sports.tennis.models import TennisMatchState, TennisPlayerRating, CourtSurface
from app.sports.tennis.baseline_engine import TennisBaselineModel, register_tennis_baseline_model
from app.sports.tennis import __all__

print("All imports successful")
print("Module exports:", __all__)

# Test TennisMatchFeatures
features = TennisMatchFeatures()
print(f"\nTennisMatchFeatures created successfully")
print(f"surface_type: {features.surface_type}")
print(f"feature_count: {features.feature_count}")
print(f"to_model_input length: {len(features.to_model_input())}")

# Test TennisFeatureBuilder
builder_features = TennisFeatureBuilder.build_features(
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
print(f"\nTennisFeatureBuilder.build_features succeeded")
print(f"ranking_diff: {builder_features.ranking_diff}")
print(f"h2h_matches_played: {builder_features.h2h_matches_played}")
print(f"home_recent_win_rate: {builder_features.home_recent_win_rate}")
print(f"home_aces_diff: {builder_features.home_aces_diff}")

# Test CourtSurface enum
print(f"\nCourtSurface values: {CourtSurface.CLAY}, {CourtSurface.GRASS}, {CourtSurface.HARD}, {CourtSurface.CARPET}")

# Test TennisPlayerRating
rating = TennisPlayerRating()
print(f"\nTennisPlayerRating created successfully")
print(f"overall_rating: {rating.overall_rating}")
rating.update_after_match(won=True, sets_won=3, games_won=6)
print(f"After match - matches_played: {rating.matches_played}, ranking_points: {rating.ranking_points}, current_ranking: {rating.current_ranking}")

# Test TennisMatchState
state = TennisMatchState(match_id=uuid4(), surface_type="hard")
print(f"\nTennisMatchState created successfully")

import uuid
print("\nAll tests passed!")
