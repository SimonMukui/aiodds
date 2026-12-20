import pickle
import numpy as np
from pathlib import Path

# Import MockModel from the correct module
from app.core.model_loader import MockModel

# Create soccer model
soccer_model = MockModel(
    sport="soccer",
    model_id="soccer_baseline_logistic",
    version="v1",
    feature_count=35
)
soccer_model.coef_ = np.zeros((35, 1))
soccer_model.intercept_ = np.array([0.0])
soccer_model.feature_names = [
    # Team strength ratings (3)
    "home_strength_rating",
    "away_strength_rating",
    "strength_diff",
    # Home/away form (4)
    "home_form_last_5",
    "away_form_last_5",
    "home_unbeaten_run",
    "away_unbeaten_run",
    # Recent results (6)
    "home_recent_wins",
    "away_recent_wins",
    "home_recent_draws",
    "away_recent_draws",
    "home_recent_losses",
    "away_recent_losses",
    # Goal statistics (6)
    "home_goals_scored_last_5",
    "away_goals_scored_last_5",
    "home_goals_conceded_last_5",
    "away_goals_conceded_last_5",
    "home_goal_diff_last_5",
    "away_goal_diff_last_5",
    # Head-to-head (6)
    "h2h_home_wins",
    "h2h_away_wins",
    "h2h_draws",
    "h2h_total_goals_avg",
    "h2h_home_goals_avg",
    "h2h_away_goals_avg",
    # Over/under trends (4)
    "home_over_2_5_pct",
    "away_over_2_5_pct",
    "home_both_teams_to_score_pct",
    "away_both_teams_to_score_pct",
    # League position (3)
    "home_league_position",
    "away_league_position",
    "position_diff",
    # Motivation/context (2)
    "home_motivation_factor",
    "away_motivation_factor",
    # Match importance (1)
    "match_importance",
]

# Create baseball model
baseball_model = MockModel(
    sport="baseball",
    model_id="baseball_baseline_logistic",
    version="v1",
    feature_count=50
)
baseball_model.coef_ = np.zeros((51, 1))
baseball_model.intercept_ = np.array([0.0])
baseball_model.feature_names = [
    # Team strength ratings (3)
    "home_team_rating",
    "away_team_rating",
    "rating_diff",
    # Offensive ratings (3)
    "home_offensive_rating",
    "away_offensive_rating",
    "offensive_rating_diff",
    # Pitching ERA stats (3)
    "home_pitcher_era",
    "away_pitcher_era",
    "era_diff",
    # Bullpen ERA (2)
    "home_bullpen_era",
    "away_bullpen_era",
    # Recent form (4)
    "home_recent_win_rate",
    "away_recent_win_rate",
    "home_recent_on_base_pct",
    "away_recent_on_base_pct",
    # Recent slugging (2)
    "home_recent_slugging_pct",
    "away_recent_slugging_pct",
    # Home/away batting stats (6)
    "home_batting_avg",
    "away_batting_avg",
    "home_on_base_pct",
    "away_on_base_pct",
    "home_slugging_pct",
    "away_slugging_pct",
    # Park factors (2)
    "home_park_factor",
    "away_park_factor",
    # Weather conditions (3)
    "home_wind_speed",
    "away_wind_speed",
    "humidity",
    # Rest days (2)
    "home_days_rest",
    "away_days_rest",
    # Injury status (2)
    "home_key_injured",
    "away_key_injured",
    # Umpire factors (2)
    "umpire_strike_zone_width",
    "umpire_strike_zone_height",
    # Game context (2)
    "game_importance",
    "day_night",
    # Inning and game state (10)
    "current_inning",
    "home_runs",
    "away_runs",
    "home_hits",
    "away_hits",
    "home_errors",
    "away_errors",
    "outs",
    "home_on_first",
    "away_on_first",
    "home_on_second",
    "away_on_second",
    "home_on_third",
    "away_on_third",
]

# Save soccer model
soccer_path = Path('app/sports/soccer/models/soccer_baseline_logistic/v1.pkl')
soccer_path.parent.mkdir(parents=True, exist_ok=True)
with open(soccer_path, 'wb') as f:
    pickle.dump(soccer_model, f)
print(f"Saved soccer model to {soccer_path}")

# Save baseball model
baseball_path = Path('app/sports/baseball/models/baseball_baseline_logistic/v1.pkl')
baseball_path.parent.mkdir(parents=True, exist_ok=True)
with open(baseball_path, 'wb') as f:
    pickle.dump(baseball_model, f)
print(f"Saved baseball model to {baseball_path}")

# Verify the files
print("\nVerifying models...")
for sport, path in [('soccer', soccer_path), ('baseball', baseball_path)]:
    with open(path, 'rb') as f:
        m = pickle.load(f)
    print(f"{sport}: {m.sport}, {m.model_id}, {m.feature_count} features")
    print(f"  Feature names count: {len(m.feature_names)}")

print("\nDone!")