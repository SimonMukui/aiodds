"""Base provider interface and utilities for sport data ingestion."""

from app.core.sport_registry import SportCode, SportConfig
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, AsyncGenerator
from datetime import datetime
import asyncio


class SportProvider(ABC):
    """Abstract base class for sport data providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider identifier."""
        pass

    @property
    @abstractmethod
    def supported_sports(self) -> set:
        """Sports this provider supports."""
        pass

    @abstractmethod
    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[dict]:
        """Fetch upcoming matches."""
        pass

    @abstractmethod
    async def fetch_live_matches(self, sport: SportCode) -> List[dict]:
        """Fetch currently live matches."""
        pass

    @abstractmethod
    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[dict]:
        """Fetch detailed match data."""
        pass

    @abstractmethod
    async def fetch_odds(self, sport: SportCode, match_id: str) -> List[dict]:
        """Fetch odds for a match."""
        pass

    @abstractmethod
    async def fetch_historical_matches(
        self, sport: SportCode, start_date: str, end_date: str
    ) -> List[dict]:
        """Fetch historical matches for training."""
        pass


class ProviderHealthChecker:
    """Health check utilities for providers."""

    @staticmethod
    async def check_provider_health(provider: SportProvider) -> dict:
        """Check if a provider is healthy and responsive."""
        try:
            # Quick health check - try fetching upcoming matches
            matches = await provider.fetch_upcoming_matches(SportCode.VOLLEYBALL, days_ahead=1)
            return {
                "healthy": True,
                "provider": provider.provider_name,
                "supported_sports": list(provider.supported_sports),
                "response_time": "quick_check",
            }
        except Exception as e:
            return {
                "healthy": False,
                "provider": provider.provider_name,
                "error": str(e),
            }


class ProviderConfig:
    """Configuration for provider connections."""

    def __init__(self, name: str, base_url: str, requires_api_key: bool = False,
                 timeout: int = 30, retry_count: int = 3):
        self.name = name
        self.base_url = base_url
        self.requires_api_key = requires_api_key
        self.timeout = timeout
        self.retry_count = retry_count


# Provider registry for managing multiple providers
_provider_registry: Dict[str, SportProvider] = {}


def register_provider(provider: SportProvider) -> None:
    """Register a provider in the global registry."""
    _provider_registry[provider.provider_name] = provider


def get_provider(name: str) -> Optional[SportProvider]:
    """Get a provider by name from the registry."""
    return _provider_registry.get(name)


def get_all_providers() -> Dict[str, SportProvider]:
    """Get all registered providers."""
    return _provider_registry.copy()