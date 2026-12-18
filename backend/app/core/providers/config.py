"""Provider configuration from application settings."""

from typing import Optional
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProviderConfig(BaseSettings):
    """Configuration for data providers."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Timeout in seconds
    timeout: int = Field(default=30, description="Request timeout in seconds")

    # Retry count
    retry_count: int = Field(default=3, description="Number of retries")

    # Sportmonks
    sportmonks_api_key: Optional[str] = Field(default=None, description="Sportmonks API key")
    sportmonks_base_url: str = Field(default="https://api.sportmonks.com/v3")

    # TheSportsAPI
    thesports_api_key: Optional[str] = Field(default=None, description="TheSportsAPI access key")
    thesports_base_url: str = Field(default="https://api.the-sports.com/v1")

    # TheOddsAPI
    the_odds_api_key: Optional[str] = Field(default=None, description="TheOddsAPI access key")
    the_odds_base_url: str = Field(default="https://api.the-odds-api.com/v4")

    # OddsJam
    oddsjam_api_key: Optional[str] = Field(default=None, description="OddsJam API key")
    oddsjam_base_url: str = Field(default="https://api.oddsjam.com")

    # Pinnacle
    pinnacle_api_key: Optional[str] = Field(default=None, description="Pinnacle API key")
    pinnacle_base_url: str = Field(default="https://api.pinnacle.com")

    # Betfair
    betfair_app_key: Optional[str] = Field(default=None, description="Betfair app key")
    betfair_username: Optional[str] = Field(default=None, description="Betfair username")
    betfair_password: Optional[str] = Field(default=None, description="Betfair password")
    betfair_base_url: str = Field(default="https://api.betfair.com/exchange/betting")

    # Free data sources
    cricsheet_base_url: str = Field(default="https://cricsheet.org/downloads")
    nba_stats_base_url: str = Field(default="https://stats.nba.com/stats")


@lru_cache
def get_provider_config() -> ProviderConfig:
    """Get cached provider configuration."""
    return ProviderConfig()


settings = get_provider_config()