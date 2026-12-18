"""Unified provider manager integrating sport-specific adapters with global manager."""

from app.core.providers import ProviderManager, provider_manager, get_provider_manager
from app.core.providers.volleyball_provider import VolleyballProvider, create_volleyball_provider, check_volleyball_provider_health
from app.core.providers.basketball_provider import BasketballProvider, create_basketball_provider, check_basketball_provider_health
from app.core.providers.cricket_provider import CricketProvider, create_cricket_provider, check_cricket_provider_health
from app.core.sport_registry import SportCode, SportRegistry, get_registry
from typing import List, Dict, Optional
import asyncio


class UnifiedProviderManager:
    """Manages providers with sport-specific adapters and global fallback."""

    def __init__(self):
        self._sport_providers: Dict[SportCode, List[SportProvider]] = {
            SportCode.VOLLEYBALL: [],
            SportCode.BASKETBALL: [],
            SportCode.CRICKET: [],
        }
        self._global_manager = get_provider_manager()

    def register_volleyball_provider(self, provider: VolleyballProvider) -> None:
        """Register a volleyball provider."""
        self._sport_providers[SportCode.VOLLEYBALL].append(provider)
        self._global_manager.register(provider, priority=10)

    def register_basketball_provider(self, provider: BasketballProvider) -> None:
        """Register a basketball provider."""
        self._sport_providers[SportCode.BASKETBALL].append(provider)
        self._global_manager.register(provider, priority=20)

    def register_cricket_provider(self, provider: CricketProvider) -> None:
        """Register a cricket provider."""
        self._sport_providers[SportCode.CRICKET].append(provider)
        self._global_manager.register(provider, priority=30)

    def register_all_mock_providers(self) -> None:
        """Register all mock providers for development/validation."""
        from app.core.providers.mock_provider import register_mock_providers

        historical, live, odds = register_mock_providers()

        # Register mock providers with sport-specific mapping
        self.register_volleyball_provider(historical)
        self.register_volleyball_provider(live)
        self.register_volleyball_provider(odds)

        self.register_basketball_provider(historical)
        self.register_basketball_provider(live)
        self.register_basketball_provider(odds)

        self.register_cricket_provider(historical)
        self.register_cricket_provider(live)
        self.register_cricket_provider(odds)

    def get_providers(self, sport: SportCode) -> List[SportProvider]:
        """Get providers for a specific sport."""
        return self._sport_providers.get(sport, [])

    async def fetch_with_fallback(
        self, sport: SportCode, method: str, *args, **kwargs
    ) -> any:
        """Try providers in priority order until one succeeds."""
        providers = self.get_providers(sport)

        last_error = None
        for provider in providers:
            try:
                func = getattr(provider, method)
                # Prepend sport as first arg since provider methods expect (self, sport, ...)
                result = await func(sport, *args, **kwargs)
                if result is not None:
                    return result
            except Exception as e:
                last_error = e
                continue

        if last_error:
            raise last_error
        return None

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[dict]:
        """Fetch upcoming matches for a sport using fallback."""
        return await self.fetch_with_fallback(sport, "fetch_upcoming_matches", days_ahead)

    async def fetch_live_matches(self, sport: SportCode) -> List[dict]:
        """Fetch live matches for a sport using fallback."""
        return await self.fetch_with_fallback(sport, "fetch_live_matches")

    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[dict]:
        """Fetch match details for a sport using fallback."""
        return await self.fetch_with_fallback(sport, "fetch_match_details", match_id)

    async def fetch_odds(self, sport: SportCode, match_id: str) -> List[dict]:
        """Fetch odds for a match using fallback."""
        return await self.fetch_with_fallback(sport, "fetch_odds", match_id)

    async def fetch_historical_matches(
        self, sport: SportCode, start_date: str, end_date: str
    ) -> List[dict]:
        """Fetch historical matches for a sport using fallback."""
        return await self.fetch_with_fallback(
            sport, "fetch_historical_matches", start_date, end_date
        )

    def get_supported_markets(self, sport: SportCode) -> List:
        """Get supported markets for a sport."""
        from app.core.sport_registry import MarketType
        registry = get_registry()
        return registry.get_supported_markets(sport)

    def validate_market(self, sport: SportCode, market) -> bool:
        """Validate if market is supported for sport."""
        from app.core.sport_registry import MarketType
        return self.validate_market(sport, market)


# Global unified provider manager instance
unified_provider_manager = UnifiedProviderManager()


def get_unified_provider_manager() -> UnifiedProviderManager:
    """Get global unified provider manager."""
    return unified_provider_manager