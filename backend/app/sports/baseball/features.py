"""Baseball-specific feature engineering and builder.

This module provides the BaseballMatchFeatures dataclass and
BaseballFeatureBuilder class implementing build_features method, following
the patterns established in other sports feature modules.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class BaseballMatchFeatures:
    """Dataclass representing baseball match features for probability prediction.

    Features include team strength ratings, offensive/pitching statistics,
    recent form, home/away splits, park factors, weather conditions, rest
    days, injury status, umpire factors, and game context used for
    pre-match and live prediction models.
    """

    # Team strength ratings
    home_team_rating: float = 1500.0
    away_team_rating: float = 1500.0
    rating_diff: float = 0.0

    # Team offensive stats (season averages)
    home_offensive_rating: float = 0.0
    away_offensive_rating: float = 0.0
    offensive_rating_diff: float = 0.0

    # Team pitching stats (season averages)
    home_pitcher_era: float = 4.00
    away_pitcher_era: float = 4.00
    era_diff: float = 0.0

    # Bullpen stats
    home_bullpen_era: float = 3.80
    away_bullpen_era: float = 3.80

    # Recent form (last 10 games)
    home_recent_win_rate: float = 0.500
    away_recent_win_rate: float = 0.500
    home_recent_on_base_pct: float = 0.320
    away_recent_on_base_pct: float = 0.320
    home_recent_slugging_pct: float = 0.410
    away_recent_slugging_pct: float = 0.410

    # Home/away splits (season averages)
    home_batting_avg: float = 0.250
    away_batting_avg: float = 0.250
    home_on_base_pct: float = 0.320
    away_on_base_pct: float = 0.320
    home_slugging_pct: float = 0.410
    away_slugging_pct: float = 0.410

    # Park factors
    home_park_factor: float = 1.0
    away_park_factor: float = 1.0

    # Weather conditions
    home_wind_speed: float = 0.0
    away_wind_speed: float = 0.0
    humidity: float = 50.0

    # Rest days (since last game)
    home_days_rest: int = 0
    away_days_rest: int = 0
    rest_days_diff: float = 0.0  # home_rest - away_rest

    # Injury status (number of key players injured)
    home_key_injured: int = 0
    away_key_injured: int = 0

    # Umpire factors
    umpire_strike_zone_width: float = 25.0
    umpire_strike_zone_height: float = 35.0

    # Game context
    game_importance: float = 1.0  # 0.0 to 1.0, playoffs > regular season
    day_night: str = "day"  # "day" or "night"

    # Inning and game state (for live predictions)
    current_inning: int = 1
    home_runs: int = 0
    away_runs: int = 0
    home_hits: int = 0
    away_hits: int = 0
    home_errors: int = 0
    away_errors: int = 0
    outs: int = 0
    home_on_first: bool = False
    away_on_first: bool = False
    home_on_second: bool = False
    away_on_second: bool = False
    home_on_third: bool = False
    away_on_third: bool = False

    def to_model_input(self) -> List[float]:
        """Convert the features to a flat list for model input.

        Returns:
            List of float values in the order expected by the model.
        """
        return [
            # Team strength ratings (3)
            float(self.home_team_rating),
            float(self.away_team_rating),
            float(self.rating_diff),

            # Offensive ratings (3)
            float(self.home_offensive_rating),
            float(self.away_offensive_rating),
            float(self.offensive_rating_diff),

            # Pitching ERA stats (3)
            float(self.home_pitcher_era),
            float(self.away_pitcher_era),
            float(self.era_diff),

            # Bullpen ERA (2)
            float(self.home_bullpen_era),
            float(self.away_bullpen_era),

            # Recent form (4)
            float(self.home_recent_win_rate),
            float(self.away_recent_win_rate),
            float(self.home_recent_on_base_pct),
            float(self.away_recent_on_base_pct),

            # Recent slugging (2)
            float(self.home_recent_slugging_pct),
            float(self.away_recent_slugging_pct),

            # Home/away batting stats (6)
            float(self.home_batting_avg),
            float(self.away_batting_avg),
            float(self.home_on_base_pct),
            float(self.away_on_base_pct),
            float(self.home_slugging_pct),
            float(self.away_slugging_pct),

            # Park factors (2)
            float(self.home_park_factor),
            float(self.away_park_factor),

            # Weather conditions (3)
            float(self.home_wind_speed),
            float(self.away_wind_speed),
            float(self.humidity),

            # Rest days (3)
            float(self.home_days_rest),
            float(self.away_days_rest),
            float(self.rest_days_diff),

            # Injury status (2)
            float(self.home_key_injured),
            float(self.away_key_injured),

            # Umpire factors (2)
            float(self.umpire_strike_zone_width),
            float(self.umpire_strike_zone_height),

            # Game context (2)
            float(self.game_importance),
            1.0 if self.day_night == "night" else 0.0,

            # Inning and game state (10)
            float(self.current_inning),
            float(self.home_runs),
            float(self.away_runs),
            float(self.home_hits),
            float(self.away_hits),
            float(self.home_errors),
            float(self.away_errors),
            float(self.outs),
            1.0 if self.home_on_first else 0.0,
            1.0 if self.away_on_first else 0.0,
            1.0 if self.home_on_second else 0.0,
            1.0 if self.away_on_second else 0.0,
            1.0 if self.home_on_third else 0.0,
            1.0 if self.away_on_third else 0.0,
        ]

    @property
    def feature_count(self) -> int:
        """Return the total number of features.

        Returns the count of features in the model input list.
        """
        return len(self.to_model_input())


class BaseballFeatureBuilder:
    """Builder class for constructing BaseballMatchFeatures from match data.

    Implements the build_features method that takes team information,
    match state, pitching data, recent form, and game context to produce
    a populated BaseballMatchFeatures dataclass with all features.
    """

    def __init__(self):
        pass

    def build_features(
        self,
        home_team: Any,
        away_team: Any,
        home_rating: Any | None = None,
        away_rating: Any | None = None,
        home_pitcher: Any | None = None,
        away_pitcher: Any | None = None,
        home_recent_stats: Any | None = None,
        away_recent_stats: Any | None = None,
        park_factors: Any | None = None,
        weather: Any | None = None,
        rest_days: Any | None = None,
        injuries: Any | None = None,
        umpire: Any | None = None,
        game_context: Any | None = None,
        current_inning: int = 1,
        home_runs: int = 0,
        away_runs: int = 0,
        home_hits: int = 0,
        away_hits: int = 0,
        home_errors: int = 0,
        away_errors: int = 0,
        outs: int = 0,
        home_on_first: bool = False,
        away_on_first: bool = False,
        home_on_second: bool = False,
        away_on_second: bool = False,
        home_on_third: bool = False,
        away_on_third: bool = False,
    ) -> BaseballMatchFeatures:
        """Build complete feature vector for a baseball match.

        Args:
            home_team: Home team object or identifier
            away_team: Away team object or identifier
            home_rating: Optional home team rating object
            away_rating: Optional away team rating object
            home_pitcher: Optional home starting pitcher object
            away_pitcher: Optional away starting pitcher object
            home_recent_stats: Optional home recent form stats
            away_recent_stats: Optional away recent form stats
            park_factors: Optional park factor data
            weather: Optional weather data
            rest_days: Optional rest days data
            injuries: Optional injury data
            umpire: Optional umpire data
            game_context: Optional game context data
            current_inning: Current inning (1-9)
            home_runs: Home team runs scored
            away_runs: Away team runs scored
            home_hits: Home team hits
            away_hits: Away team hits
            home_errors: Home team errors
            away_errors: Away team errors
            outs: Current outs in inning
            home_on_first: Whether runner on first base (home)
            away_on_first: Whether runner on first base (away)
            home_on_second: Whether runner on second base (home)
            away_on_second: Whether runner on second base (away)
            home_on_third: Whether runner on third base (home)
            away_on_third: Whether runner on third base (away)

        Returns:
            BaseballMatchFeatures dataclass with all features populated.
        """
        # Initialize default ratings
        if home_rating:
            features_home_rating = home_rating.overall_rating if hasattr(home_rating, 'overall_rating') else 1500.0
            features_away_rating = away_rating.overall_rating if hasattr(away_rating, 'overall_rating') else 1500.0
        else:
            features_home_rating = 1500.0
            features_away_rating = 1500.0

        rating_diff = features_home_rating - features_away_rating

        # Set offensive ratings
        home_offensive_rating = features_home_rating
        away_offensive_rating = features_away_rating
        offensive_rating_diff = features_home_rating - features_away_rating

        # Set pitcher ERA
        home_pitcher_era = home_pitcher.era if home_pitcher and hasattr(home_pitcher, 'era') else 4.00
        away_pitcher_era = away_pitcher.era if away_pitcher and hasattr(away_pitcher, 'era') else 4.00
        era_diff = home_pitcher_era - away_pitcher_era

        # Bullpen ERA (use team defensive ERA as proxy)
        home_bullpen_era = getattr(home_pitcher, 'bullpen_era', 3.80) if home_pitcher else 3.80
        away_bullpen_era = getattr(away_pitcher, 'bullpen_era', 3.80) if away_pitcher else 3.80

        # Set recent form
        home_recent_win_rate = 0.500
        away_recent_win_rate = 0.500
        home_recent_on_base_pct = 0.320
        away_recent_on_base_pct = 0.320
        home_recent_slugging_pct = 0.410
        away_recent_slugging_pct = 0.410

        if home_recent_stats:
            home_recent_win_rate = getattr(home_recent_stats, 'win_rate', 0.500)
            home_recent_on_base_pct = getattr(home_recent_stats, 'on_base_pct', 0.320)
            home_recent_slugging_pct = getattr(home_recent_stats, 'slugging_pct', 0.410)

        if away_recent_stats:
            away_recent_win_rate = getattr(away_recent_stats, 'win_rate', 0.500)
            away_recent_on_base_pct = getattr(away_recent_stats, 'on_base_pct', 0.320)
            away_recent_slugging_pct = getattr(away_recent_stats, 'slugging_pct', 0.410)

        # Set park factors
        home_park_factor = 1.0
        away_park_factor = 1.0
        if park_factors:
            home_park_factor = getattr(park_factors, 'home_factor', 1.0) if hasattr(park_factors, 'home_factor') else 1.0
            away_park_factor = getattr(park_factors, 'away_factor', 1.0) if hasattr(park_factors, 'away_factor') else 1.0

        # Set weather
        home_wind_speed = 0.0
        away_wind_speed = 0.0
        humidity = 50.0
        if weather:
            home_wind_speed = getattr(weather, 'home_wind_speed', 0.0) if hasattr(weather, 'home_wind_speed') else 0.0
            away_wind_speed = getattr(weather, 'away_wind_speed', 0.0) if hasattr(weather, 'away_wind_speed') else 0.0
            humidity = getattr(weather, 'humidity', 50.0) if hasattr(weather, 'humidity') else 50.0

        # Set rest days
        home_days_rest = 0
        away_days_rest = 0
        if rest_days:
            home_days_rest = getattr(rest_days, 'home_rest', 0) if hasattr(rest_days, 'home_rest') else 0
            away_days_rest = getattr(rest_days, 'away_rest', 0) if hasattr(rest_days, 'away_rest') else 0
        rest_days_diff = float(home_days_rest) - float(away_days_rest)

        # Set injury status
        home_key_injured = 0
        away_key_injured = 0
        if injuries:
            home_key_injured = getattr(injuries, 'home_key_injured', 0) if hasattr(injuries, 'home_key_injured') else 0
            away_key_injured = getattr(injuries, 'away_key_injured', 0) if hasattr(injuries, 'away_key_injured') else 0

        # Set umpire factors
        umpire_strike_zone_width = 25.0
        umpire_strike_zone_height = 35.0
        if umpire:
            umpire_strike_zone_width = getattr(umpire, 'strike_zone_width', 25.0) if hasattr(umpire, 'strike_zone_width') else 25.0
            umpire_strike_zone_height = getattr(umpire, 'strike_zone_height', 35.0) if hasattr(umpire, 'strike_zone_height') else 35.0

        # Set game context
        game_importance = 1.0
        day_night = "day"
        if game_context:
            game_importance = getattr(game_context, 'importance', 1.0) if hasattr(game_context, 'importance') else 1.0
            day_night = getattr(game_context, 'day_night', 'day') if hasattr(game_context, 'day_night') else 'day'

        # Set inning and game state
        # Use provided values or defaults
        inning = current_inning
        hr = home_runs
        ar = away_runs
        hh = home_hits
        ah = away_hits
        he = home_errors
        ae = away_errors
        o = outs
        hof = home_on_first
        aof = away_on_first
        hos = home_on_second
        aos = away_on_second
        hoy = home_on_third
        aoy = away_on_third

        return BaseballMatchFeatures(
            # Team strength ratings
            home_team_rating=features_home_rating,
            away_team_rating=features_away_rating,
            rating_diff=rating_diff,

            # Team offensive stats
            home_offensive_rating=home_offensive_rating,
            away_offensive_rating=away_offensive_rating,
            offensive_rating_diff=offensive_rating_diff,

            # Team pitching stats
            home_pitcher_era=home_pitcher_era,
            away_pitcher_era=away_pitcher_era,
            era_diff=era_diff,

            # Bullpen stats
            home_bullpen_era=home_bullpen_era,
            away_bullpen_era=away_bullpen_era,

            # Recent form
            home_recent_win_rate=home_recent_win_rate,
            away_recent_win_rate=away_recent_win_rate,
            home_recent_on_base_pct=home_recent_on_base_pct,
            away_recent_on_base_pct=away_recent_on_base_pct,
            home_recent_slugging_pct=home_recent_slugging_pct,
            away_recent_slugging_pct=away_recent_slugging_pct,

            # Home/away splits
            home_batting_avg=getattr(home_recent_stats, 'batting_avg', 0.250) if home_recent_stats else 0.250,
            away_batting_avg=getattr(away_recent_stats, 'batting_avg', 0.250) if away_recent_stats else 0.250,
            home_on_base_pct=getattr(home_recent_stats, 'on_base_pct', 0.320) if home_recent_stats else 0.320,
            away_on_base_pct=getattr(away_recent_stats, 'on_base_pct', 0.320) if away_recent_stats else 0.320,
            home_slugging_pct=getattr(home_recent_stats, 'slugging_pct', 0.410) if home_recent_stats else 0.410,
            away_slugging_pct=getattr(away_recent_stats, 'slugging_pct', 0.410) if away_recent_stats else 0.410,

            # Park factors
            home_park_factor=home_park_factor,
            away_park_factor=away_park_factor,

            # Weather conditions
            home_wind_speed=home_wind_speed,
            away_wind_speed=away_wind_speed,
            humidity=humidity,

            # Rest days
            home_days_rest=home_days_rest,
            away_days_rest=away_days_rest,
            rest_days_diff=rest_days_diff,

            # Injury status
            home_key_injured=home_key_injured,
            away_key_injured=away_key_injured,

            # Umpire factors
            umpire_strike_zone_width=umpire_strike_zone_width,
            umpire_strike_zone_height=umpire_strike_zone_height,

            # Game context
            game_importance=game_importance,
            day_night=day_night,

            # Inning and game state
            current_inning=inning,
            home_runs=hr,
            away_runs=ar,
            home_hits=hh,
            away_hits=ah,
            home_errors=he,
            away_errors=ae,
            outs=o,
            home_on_first=hof,
            away_on_first=aof,
            home_on_second=hos,
            away_on_second=aos,
            home_on_third=hoy,
            away_on_third=aoy,
        )