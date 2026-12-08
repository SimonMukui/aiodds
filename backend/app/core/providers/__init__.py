"""Provider interfaces for data ingestion."""
from app.core.sport_registry import SportProvider, SportCode
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, AsyncGenerator
from datetime import datetime
import asyncio


class HistoricalProvider(SportProvider, ABC):
    """Extended provider for historical data ingestion."""

    @abstractmethod
    async def fetch_historical_matches(
        self, sport: SportCode, start_date: datetime, end_date: datetime
    ) -> List[Dict]:
        """Fetch historical matches for training/backtesting."""
        pass

    @abstractmethod
    async def fetch_match_events(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Fetch detailed event timeline for a match."""
        pass

    @abstractmethod
    async def fetch_player_stats(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Fetch player-level statistics."""
        pass


class LiveProvider(SportProvider, ABC):
    """Extended provider for live data ingestion."""

    @abstractmethod
    async def subscribe_live_updates(
        self, sport: SportCode, match_ids: List[str]
    ) -> AsyncGenerator[Dict, None]:
        """Subscribe to live match updates."""
        pass

    @abstractmethod
    async def fetch_live_odds(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Fetch current live odds."""
        pass


class OddsProvider(SportProvider, ABC):
    """Extended provider for odds data."""

    @abstractmethod
    async def fetch_pre_match_odds(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Fetch pre-match odds from all bookmakers."""
        pass

    @abstractmethod
    async def fetch_odds_history(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Fetch odds movement history."""
        pass

    @abstractmethod
    async def get_best_odds(
        self, sport: SportCode, match_id: str, market: str, selection: str
    ) -> Optional[Dict]:
        """Get best available odds for a selection."""
        pass


class ProviderManager:
    """Manages multiple providers with priority and fallback."""

    def __init__(self):
        self._providers: Dict[SportCode, List[SportProvider]] = {}
        self._provider_priority: Dict[str, int] = {}  # provider_name -> priority (lower = higher priority)

    def register(self, provider: SportProvider, priority: int = 100) -> None:
        """Register a provider with priority."""
        for sport in provider.supported_sports:
            if sport not in self._providers:
                self._providers[sport] = []
            self._providers[sport].append(provider)

        self._provider_priority[provider.provider_name] = priority
        # Sort by priority
        for sport in self._providers:
            self._providers[sport].sort(key=lambda p: self._provider_priority.get(p.provider_name, 100))

    def get_providers(self, sport: SportCode) -> List[SportProvider]:
        """Get all providers for a sport, sorted by priority."""
        return self._providers.get(sport, [])

    def get_best_provider(self, sport: SportCode) -> Optional[SportProvider]:
        """Get highest priority provider for a sport."""
        providers = self.get_providers(sport)
        return providers[0] if providers else None

    async def fetch_with_fallback(
        self, sport: SportCode, method: str, *args, **kwargs
    ) -> any:
        """Try providers in priority order until one succeeds."""
        providers = self.get_providers(sport)

        last_error = None
        for provider in providers:
            try:
                func = getattr(provider, method)
                result = await func(*args, **kwargs)
                if result is not None:
                    return result
            except Exception as e:
                last_error = e
                continue

        if last_error:
            raise last_error
        return None


# Global provider manager
provider_manager = ProviderManager()


def get_provider_manager() -> ProviderManager:
    """Get global provider manager."""
    return provider_manager


# Health monitoring exports
from app.core.providers.health import (
    HealthChecker,
    HealthStatus,
    HealthCheckResult,
    ProviderMetrics,
    ProviderMetricsCollector,
    get_health_checker,
    start_health_checker,
    stop_health_checker,
)

__all__ = [
    "HistoricalProvider",
    "LiveProvider",
    "OddsProvider",
    "ProviderManager",
    "provider_manager",
    "get_provider_manager",
    "HealthChecker",
    "HealthStatus",
    "HealthCheckResult",
    "ProviderMetrics",
    "ProviderMetricsCollector",
    "get_health_checker",
    "start_health_checker",
    "stop_health_checker",
]