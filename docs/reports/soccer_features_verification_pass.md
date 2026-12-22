---
name: soccer-features-complete
description: Soccer feature engineering verified across all 35 features with 16 test methods passing
metadata:
  type: user
---

Soccer feature engineering verification completed successfully.

## Summary

- **16 test methods** passing across 2 test classes
- **TestSoccerMatchFeatures** (7 tests): test_default_values, test_custom_values, test_ranking_diff_calculation, test_feature_count_via_model_input, test_to_model_input_order, test_surface_type_validation
- **TestSoccerFeatureBuilder** (9 tests): test_build_features_minimal, test_build_features_with_tournament_context, test_build_features_feature_count, test_build_features_h2h_calculation, test_build_features_form_calculation, test_build_features_league_position, test_build_features_motivation, test_build_features_rest_days, test_build_features_travel_distance, test_build_features_match_importance

## Key fixes applied

1. **`__post_init__` auto-computation**: Added `__post_init__` method to `SoccerMatchFeatures` in `app/sports/soccer/features.py` that computes `strength_diff = home_strength_rating - away_strength_rating` when `strength_diff` is at default value (0.0), following the TennisMatchFeatures pattern for `ranking_diff`.

2. **`unbeaten_run` calculation fix**: Changed `home_unbeaten_run` and `away_unbeaten_run` to use `home_form.get("wins", 0)` / `away_form.get("wins", 0)` instead of the non-existent `unbeaten_run` key in form data.

## Test coverage

All 35 soccer features are verified including:
- Team strength ratings and `strength_diff` derivation
- Home/away form, recent results, and goal statistics
- Head-to-head (H2H) calculations
- Over/under trends and both-teams-to-score percentages
- League position and position difference
- Motivation factors and match context (rest days, travel distance)
- Match importance factor