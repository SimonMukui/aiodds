"""Base interfaces for data providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional
from uuid import UUID
from enum import Enum


class ProviderType(str, Enum):
    """Types of data providers."""
    HISTORICAL = "historical"
    LIVE = "live"
    ODDS = "odds"


class ProviderStatus(str, Enum):
    """Provider health status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    DOWN = "down"
    MAINTENANCE = "maintenance"
    UNKNOWN = "unknown"


@dataclass
class ProviderHealth:
    """Provider health check result."""
    provider_name: str
    provider_type: ProviderType
    status: ProviderStatus
    last_check: datetime
    latency_ms: Optional[float] = None
    error_message: Optional[str] = None
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class IngestionResult:
    """Result of a data ingestion operation."""
    success: bool
    records_processed: int = 0
    records_created: int = 0
    records_updated: int = 0
    records_failed: int = 0
    errors: list[str] = None
    metadata: dict = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.metadata is None:
            self.metadata = {}


class BaseProvider(ABC):
    """Abstract base class for all data providers."""

    def __init__(self, name: str, provider_type: ProviderType, config: dict = None):
        self.name = name
        self.provider_type = provider_type
        self.config = config or {}
        self._health = ProviderHealth(
            provider_name=name,
            provider_type=provider_type,
            status=ProviderStatus.UNKNOWN,
            last_check=datetime.utcnow(),
        )

    @property
    def health(self) -> ProviderHealth:
        return self._health

    @abstractmethod
    async def health_check(self) -> ProviderHealth:
        """Check provider health and update internal status."""
        pass

    @abstractmethod
    async def fetch(self, **kwargs) -> IngestionResult:
        """Fetch data from provider. Implementation specific."""
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def close(self):
        """Cleanup resources."""
        pass


class HistoricalProvider(BaseProvider):
    """Base class for historical data providers."""

    def __init__(self, name: str, config: dict = None):
        super().__init__(name, ProviderType.HISTORICAL, config)

    @abstractmethod
    async def fetch_matches(
        self,
        sport: str,
        competition: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        **kwargs
    ) -> IngestionResult:
        """Fetch historical matches."""
        pass

    @abstractmethod
    async def fetch_teams(
        self,
        sport: str,
        competition: Optional[str] = None,
        **kwargs
    ) -> IngestionResult:
        """Fetch teams."""
        pass

    @abstractmethod
    async def fetch_players(
        self,
        sport: str,
        team: Optional[str] = None,
        **kwargs
    ) -> IngestionResult:
        """Fetch players."""
        pass

    @abstractmethod
    async def fetch_match_events(
        self,
        match_id: str,
        **kwargs
    ) -> IngestionResult:
        """Fetch detailed match events (point-by-point, ball-by-ball)."""
        pass


class LiveProvider(BaseProvider):
    """Base class for live data providers."""

    def __init__(self, name: str, config: dict = None):
        super().__init__(name, ProviderType.LIVE, config)
        self._subscriptions: dict[str, Any] = {}

    @abstractmethod
    async def subscribe_match(self, match_id: str, callback) -> bool:
        """Subscribe to live updates for a match."""
        pass

    @abstractmethod
    async def unsubscribe_match(self, match_id: str) -> bool:
        """Unsubscribe from live updates."""
        pass

    @abstractmethod
    async def get_live_matches(self, sport: Optional[str] = None) -> list[dict]:
        """Get currently live matches."""
        pass

    @abstractmethod
    async def get_match_state(self, match_id: str) -> Optional[dict]:
        """Get current match state."""
        pass


class OddsProvider(BaseProvider):
    """Base class for odds providers."""

    def __init__(self, name: str, config: dict = None):
        super().__init__(name, ProviderType.ODDS, config)

    @abstractmethod
    async def fetch_odds(
        self,
        sport: Optional[str] = None,
        competition: Optional[str] = None,
        match_ids: Optional[list[str]] = None,
        markets: Optional[list[str]] = None,
        **kwargs
    ) -> IngestionResult:
        """Fetch current odds."""
        pass

    @abstractmethod
    async def fetch_historical_odds(
        self,
        match_id: str,
        markets: Optional[list[str]] = None,
        **kwargs
    ) -> IngestionResult:
        """Fetch historical odds for a match."""
        pass

    @abstractmethod
    async def get_supported_markets(self, sport: str) -> list[str]:
        """Get list of supported markets for a sport."""
        pass

    @abstractmethod
    async def get_supported_bookmakers(self) -> list[str]:
        """Get list of supported bookmakers."""
        pass


# Provider registry for dynamic provider management
class ProviderRegistry:
    """Registry for managing data providers."""

    def __init__(self):
        self._providers: dict[str, BaseProvider] = {}
        self._by_type: dict[ProviderType, list[BaseProvider]] = {
            ProviderType.HISTORICAL: [],
            ProviderType.LIVE: [],
            ProviderType.ODDS: [],
        }

    def register(self, provider: BaseProvider) -> None:
        """Register a provider."""
        self._providers[provider.name] = provider
        self._by_type[provider.provider_type].append(provider)

    def unregister(self, name: str) -> bool:
        """Unregister a provider."""
        if name in self._providers:
            provider = self._providers.pop(name)
            self._by_type[provider.provider_type].remove(provider)
            return True
        return False

    def get(self, name: str) -> Optional[BaseProvider]:
        """Get provider by name."""
        return self._providers.get(name)

    def get_by_type(self, provider_type: ProviderType) -> list[BaseProvider]:
        """Get all providers of a type."""
        return self._by_type.get(provider_type, [])

    def get_all(self) -> list[BaseProvider]:
        """Get all registered providers."""
        return list(self._providers.values())

    async def health_check_all(self) -> dict[str, ProviderHealth]:
        """Run health checks on all providers."""
        results = {}
        for provider in self._providers.values():
            try:
                health = await provider.health_check()
                results[provider.name] = health
            except Exception as e:
                results[provider.name] = ProviderHealth(
                    provider_name=provider.name,
                    provider_type=provider.provider_type,
                    status=ProviderStatus.DOWN,
                    last_check=datetime.utcnow(),
                    error_message=str(e),
                )
        return results


# Global registry instance
provider_registry = ProviderRegistry()