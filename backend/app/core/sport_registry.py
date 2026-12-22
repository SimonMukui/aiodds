"""Sport registry for dynamic sport management and extensibility."""
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import StrEnum

logger = logging.getLogger(__name__)


class SportCode(StrEnum):
    """Supported sport codes."""
    VOLLEYBALL = "volleyball"
    BASKETBALL = "basketball"
    CRICKET = "cricket"
    SOCCER = "soccer"
    BASEBALL = "baseball"


class MarketType(StrEnum):
    """Standard market types across sports."""
    MATCH_WINNER = "match_winner"
    SET_WINNER = "set_winner"
    GAME_WINNER = "game_winner"
    TOTAL_POINTS = "total_points"
    HANDICAP = "handicap"
    FIRST_TO_X = "first_to_x"
    CORRECT_SCORE = "correct_score"
    OVER_UNDER = "over_under"
    PLAYER_PROPS = "player_props"


class PeriodType(StrEnum):
    """Match period types."""
    PRE_MATCH = "pre_match"
    SET = "set"
    GAME = "game"
    INNING = "inning"
    QUARTER = "quarter"
    HALF = "half"
    OVERTIME = "overtime"


@dataclass
class SportConfig:
    """Configuration for a sport."""
    code: SportCode
    name: str
    # Period structure
    period_type: PeriodType
    max_periods: int
    winning_periods: int  # e.g., best of 5 = 3
    # Scoring
    scoring_unit: str  # "point", "run", "goal"
    rally_scoring: bool = True  # True for volleyball, False for basketball
    # Time
    has_clock: bool = False
    clock_direction: str = "countdown"  # "countdown" or "countup"
    period_duration_seconds: int | None = None
    # Markets
    supported_markets: list[MarketType] = field(default_factory=list)
    # Features
    has_rotations: bool = False
    has_player_positions: bool = False
    has_home_advantage: bool = True
    # In-play features
    supports_live_betting: bool = True
    momentum_window_seconds: int = 300
    # Data requirements
    requires_detailed_events: bool = True
    event_types: list[str] = field(default_factory=list)
    # Model configuration
    model_features: list[str] = field(default_factory=list)
    calibration_method: str = "isotonic"


# Sport configurations
SPORT_CONFIGS: dict[SportCode, SportConfig] = {
    SportCode.VOLLEYBALL: SportConfig(
        code=SportCode.VOLLEYBALL,
        name="Volleyball",
        period_type=PeriodType.SET,
        max_periods=5,
        winning_periods=3,
        scoring_unit="point",
        rally_scoring=True,
        has_clock=False,
        supported_markets=[
            MarketType.MATCH_WINNER,
            MarketType.SET_WINNER,
            MarketType.TOTAL_POINTS,
            MarketType.HANDICAP,
            MarketType.FIRST_TO_X,
            MarketType.CORRECT_SCORE,
        ],
        has_rotations=True,
        has_player_positions=True,
        event_types=[
            "serve", "attack", "block", "dig", "set", "reception",
            "point_won", "rotation", "timeout", "substitution", "challenge"
        ],
        model_features=[
            "rotation_advantage", "serve_efficiency", "attack_efficiency",
            "block_efficiency", "reception_quality", "momentum",
            "pressure_situation", "home_advantage", "set_momentum"
        ],
    ),
    SportCode.BASKETBALL: SportConfig(
        code=SportCode.BASKETBALL,
        name="Basketball",
        period_type=PeriodType.QUARTER,
        max_periods=4,
        winning_periods=0,  # No "winning periods" concept
        scoring_unit="point",
        rally_scoring=False,
        has_clock=True,
        clock_direction="countdown",
        period_duration_seconds=12 * 60,  # 12 minutes
        supported_markets=[
            MarketType.MATCH_WINNER,
            MarketType.TOTAL_POINTS,
            MarketType.HANDICAP,
            MarketType.OVER_UNDER,
            MarketType.PLAYER_PROPS,
        ],
        has_rotations=False,
        has_player_positions=True,
        event_types=[
            "shot", "rebound", "assist", "turnover", "foul", "timeout",
            "substitution", "free_throw", "three_pointer"
        ],
        model_features=[
            "pace", "offensive_rating", "defensive_rating", "effective_fg_pct",
            "turnover_rate", "rebound_rate", "free_throw_rate", "home_advantage",
            "rest_days", "back_to_back", "clutch_performance"
        ],
    ),
    SportCode.CRICKET: SportConfig(
        code=SportCode.CRICKET,
        name="Cricket",
        period_type=PeriodType.INNING,
        max_periods=4,  # Test: 4, ODI: 2, T20: 2
        winning_periods=0,
        scoring_unit="run",
        rally_scoring=False,
        has_clock=False,
        supported_markets=[
            MarketType.MATCH_WINNER,
            MarketType.TOTAL_POINTS,
            MarketType.HANDICAP,
            MarketType.OVER_UNDER,
            MarketType.PLAYER_PROPS,
            MarketType.FIRST_TO_X,
        ],
        has_rotations=False,
        has_player_positions=False,
        event_types=[
            "ball", "run", "wicket", "boundary", "wide", "no_ball",
            "bye", "leg_bye", "over_complete", "innings_break", "powerplay"
        ],
        model_features=[
            "run_rate", "required_run_rate", "wickets_in_hand", "partnership",
            "batting_strength", "bowling_strength", "pitch_condition",
            "weather_impact", "powerplay_performance", "death_overs_skill"
        ],
    ),
    SportCode.BASEBALL: SportConfig(
        code=SportCode.BASEBALL,
        name="Baseball",
        period_type=PeriodType.INNING,
        max_periods=9,
        winning_periods=0,
        scoring_unit="point",
        rally_scoring=False,
        has_clock=False,
        supported_markets=[
            MarketType.MATCH_WINNER,
            MarketType.TOTAL_POINTS,
            MarketType.OVER_UNDER,
        ],
        has_rotations=True,
        has_player_positions=True,
        has_home_advantage=True,
        supports_live_betting=True,
        momentum_window_seconds=300,
        requires_detailed_events=True,
        event_types=[
            "at_bat", "run", "hit", "home_run", "strikeout", "walk",
            "out", "error", "steal", "caught_stealing", "pickoff",
            "inning", "substitution"
        ],
        model_features=[
            "home_team_rating", "away_team_rating", "rating_diff",
            "home_offensive_rating", "away_offensive_rating", "offensive_rating_diff",
            "home_pitcher_era", "away_pitcher_era", "era_diff",
            "home_bullpen_era", "away_bullpen_era",
            "home_recent_win_rate", "away_recent_win_rate",
            "home_recent_on_base_pct", "away_recent_on_base_pct",
            "home_recent_slugging_pct", "away_recent_slugging_pct",
            "home_batting_avg", "away_batting_avg",
            "home_on_base_pct", "away_on_base_pct",
            "home_slugging_pct", "away_slugging_pct",
            "home_park_factor", "away_park_factor",
            "home_wind_speed", "away_wind_speed", "humidity",
            "home_days_rest", "away_days_rest",
            "home_key_injured", "away_key_injured",
            "umpire_strike_zone_width", "umpire_strike_zone_height",
            "game_importance", "is_night",
            "current_inning", "home_runs", "away_runs",
            "home_hits", "away_hits", "home_errors", "away_errors",
            "outs", "home_on_first", "away_on_first",
            "home_on_second", "away_on_second", "home_on_third", "away_on_third",
            "rest_days_diff",
        ],
    ),
    SportCode.SOCCER: SportConfig(
        code=SportCode.SOCCER,
        name="Soccer",
        period_type=PeriodType.HALF,
        max_periods=2,
        winning_periods=0,
        scoring_unit="goal",
        rally_scoring=False,
        has_clock=True,
        clock_direction="countup",
        period_duration_seconds=45 * 60,
        supported_markets=[
            MarketType.MATCH_WINNER,
            MarketType.TOTAL_POINTS,
            MarketType.HANDICAP,
            MarketType.OVER_UNDER,
            MarketType.CORRECT_SCORE,
        ],
        has_rotations=False,
        has_player_positions=True,
        has_home_advantage=True,
        supports_live_betting=True,
        momentum_window_seconds=300,
        requires_detailed_events=True,
        event_types=[
            "goal", "yellow_card", "red_card", "substitution", "corner",
            "offside", "shot", "foul", "penalty"
        ],
        model_features=[
            "home_strength_rating", "away_strength_rating", "strength_diff",
            "home_form_last_5", "away_form_last_5", "home_unbeaten_run", "away_unbeaten_run",
            "home_recent_wins", "away_recent_wins", "home_recent_draws", "away_recent_draws",
            "home_recent_losses", "away_recent_losses",
            "home_goals_scored_last_5", "away_goals_scored_last_5",
            "home_goals_conceded_last_5", "away_goals_conceded_last_5",
            "home_goal_diff_last_5", "away_goal_diff_last_5",
            "h2h_home_wins", "h2h_away_wins", "h2h_draws",
            "h2h_total_goals_avg", "h2h_home_goals_avg", "h2h_away_goals_avg",
            "home_over_2_5_pct", "away_over_2_5_pct",
            "home_both_teams_to_score_pct", "away_both_teams_to_score_pct",
            "home_league_position", "away_league_position", "position_diff",
            "home_motivation_factor", "away_motivation_factor",
            "match_importance",
        ],
    ),
}


class SportEvent(ABC):
    """Abstract base class for sport-specific events."""

    @property
    @abstractmethod
    def event_type(self) -> str:
        """Event type identifier."""
        pass

    @property
    @abstractmethod
    def period(self) -> int:
        """Period number (1-indexed)."""
        pass

    @property
    @abstractmethod
    def timestamp_seconds(self) -> float:
        """Seconds since match start."""
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: dict) -> "SportEvent":
        """Create from dictionary."""
        pass


class SportModel(ABC):
    """Abstract base class for sport-specific probability models."""

    @property
    @abstractmethod
    def sport_code(self) -> SportCode:
        """Sport code this model handles."""
        pass

    @abstractmethod
    async def predict_pre_match(self, match_id: str, features: dict) -> dict:
        """Pre-match prediction."""
        pass

    @abstractmethod
    async def predict_live(self, match_id: str, current_state: dict, features: dict) -> dict:
        """Live prediction during match."""
        pass

    @abstractmethod
    async def calibrate(self, predictions: list, outcomes: list) -> dict:
        """Calibrate model probabilities."""
        pass

    @abstractmethod
    def get_feature_names(self) -> list[str]:
        """Get list of feature names this model expects."""
        pass


class SportProvider(ABC):
    """Abstract base class for sport data providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider identifier."""
        pass

    @property
    @abstractmethod
    def supported_sports(self) -> set[SportCode]:
        """Sports this provider supports."""
        pass

    @abstractmethod
    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> list[dict]:
        """Fetch upcoming matches."""
        pass

    @abstractmethod
    async def fetch_live_matches(self, sport: SportCode) -> list[dict]:
        """Fetch currently live matches."""
        pass

    @abstractmethod
    async def fetch_match_details(self, sport: SportCode, match_id: str) -> dict | None:
        """Fetch detailed match data."""
        pass

    @abstractmethod
    async def fetch_odds(self, sport: SportCode, match_id: str) -> list[dict]:
        """Fetch odds for a match."""
        pass

    @abstractmethod
    async def fetch_historical_matches(
        self, sport: SportCode, start_date: str, end_date: str
    ) -> list[dict]:
        """Fetch historical matches for training."""
        pass


class SportRegistry:
    """Central registry for sport configurations, models, and providers."""

    def __init__(self):
        self._configs: dict[SportCode, SportConfig] = SPORT_CONFIGS.copy()
        self._models: dict[SportCode, SportModel] = {}
        self._providers: list[SportProvider] = []
        self._event_classes: dict[SportCode, type[SportEvent]] = {}

    def get_config(self, sport: SportCode) -> SportConfig:
        """Get sport configuration."""
        if sport not in self._configs:
            raise ValueError(f"Unknown sport: {sport}")
        return self._configs[sport]

    def register_model(self, sport: SportCode, model: SportModel) -> None:
        """Register a sport model."""
        if sport in self._models:
            logger.warning(f"Overwriting existing model for {sport}")
        self._models[sport] = model
        logger.info(f"Registered model for {sport}")

    def get_model(self, sport: SportCode) -> SportModel | None:
        """Get registered model for sport."""
        return self._models.get(sport)

    def register_provider(self, provider: SportProvider) -> None:
        """Register a data provider."""
        self._providers.append(provider)
        logger.info(f"Registered provider: {provider.provider_name} for {provider.supported_sports}")

    def get_providers(self, sport: SportCode) -> list[SportProvider]:
        """Get providers supporting a sport."""
        return [p for p in self._providers if sport in p.supported_sports]

    def register_event_class(self, sport: SportCode, event_class: type[SportEvent]) -> None:
        """Register sport-specific event class."""
        self._event_classes[sport] = event_class

    def get_event_class(self, sport: SportCode) -> type[SportEvent] | None:
        """Get sport-specific event class."""
        return self._event_classes.get(sport)

    def get_supported_sports(self) -> list[SportCode]:
        """Get list of all supported sports."""
        return list(self._configs.keys())

    def get_supported_markets(self, sport: SportCode) -> list[MarketType]:
        """Get supported markets for a sport."""
        return self.get_config(sport).supported_markets

    def validate_market(self, sport: SportCode, market: MarketType) -> bool:
        """Validate if market is supported for sport."""
        return market in self.get_config(sport).supported_markets


# Global registry instance
registry = SportRegistry()


def get_registry() -> SportRegistry:
    """Get global sport registry."""
    return registry
