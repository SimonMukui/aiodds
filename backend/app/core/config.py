"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    app_name: str = "AI Odds Intelligence"
    app_env: str = "production"
    debug: bool = False
    log_level: str = "INFO"
    log_format: str = "json"
    secret_key: str = Field(..., min_length=32)
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/ai_odds"
    database_pool_size: int = 20
    database_max_overflow: int = 10

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_max_connections: int = 50

    # Celery - all using database 0 for consistency with .env REDIS_URL
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    celery_task_track_started: bool = True
    celery_task_time_limit: int = 300

    # Data Providers - Historical
    cricsheet_base_url: str = "https://cricsheet.org/downloads"
    nba_stats_base_url: str = "https://stats.nba.com/stats"

    # Data Providers - Live
    sportmonks_api_key: Optional[str] = None
    sportmonks_base_url: str = "https://api.sportmonks.com/v3"
    thesports_api_key: Optional[str] = None
    thesports_base_url: str = "https://api.thesports.com/v1"

    # Data Providers - Odds
    the_odds_api_key: Optional[str] = None
    the_odds_api_base_url: str = "https://api.the-odds-api.com/v4"
    oddsjam_api_key: Optional[str] = None
    oddsjam_base_url: str = "https://api.oddsjam.com"
    pinnacle_api_key: Optional[str] = None
    pinnacle_base_url: str = "https://api.pinnacle.com"
    betfair_app_key: Optional[str] = None
    betfair_username: Optional[str] = None
    betfair_password: Optional[str] = None
    betfair_base_url: str = "https://api.betfair.com/exchange/betting"

    # Notifications
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_from: str = "noreply@aiodds.local"
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    vapid_public_key: Optional[str] = None
    vapid_private_key: Optional[str] = None
    vapid_subject: str = "mailto:admin@aiodds.local"

    # Model Configuration
    model_registry_path: str = "./data/models"
    model_version: str = "1.0.0"
    default_confidence_threshold: float = 0.6
    min_data_quality_score: float = 0.5

    # Opportunity Detection
    min_expected_value: float = 0.02
    min_probability_divergence: float = 0.03
    max_odds: float = 6.00
    min_odds: float = 1.20
    alert_cooldown_seconds: int = 300

    # Backtesting
    backtest_start_date: str = "2023-01-01"
    backtest_end_date: str = "2024-12-31"
    backtest_initial_bankroll: float = 1000.0
    backtest_stake_method: str = "flat"
    backtest_kelly_fraction: float = 0.25

    # Frontend
    vite_api_url: str = "http://localhost:8000"
    vite_ws_url: str = "ws://localhost:8000"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()