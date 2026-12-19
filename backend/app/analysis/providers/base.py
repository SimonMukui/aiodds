"""Abstract base provider pattern with priority-based fallback."""

import asyncio
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.analysis.providers.health_monitor import (
    ProviderHealthMonitor,
    health_registry,
)

logger = logging.getLogger(__name__)


class ProviderError(Exception):
    """Base exception for provider errors."""

    pass


class ProviderTimeoutError(ProviderError):
    """Timeout while fetching from provider."""

    pass


class ProviderRateLimitError(ProviderError):
    """Rate limit exceeded."""

    pass


class ProviderAuthError(ProviderError):
    """Authentication failed."""

    pass


@dataclass
class ProviderResult:
    """Result from a provider call."""

    success: bool
    data: Any | None = None
    error: str | None = None
    latency_ms: float = 0.0
    provider: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def __bool__(self) -> bool:
        """Return True if the provider result indicates success."""
        return self.success


@dataclass
class PriorityProvider:
    """Wrapper for a provider with its priority and health monitor."""

    provider: "BaseProvider"
    priority: int
    health_monitor: ProviderHealthMonitor | None = None

    def is_healthy(self) -> bool:
        """Check if provider is healthy."""
        if not self.health_monitor:
            return True
        return self.health_monitor.is_healthy

    def is_available(self) -> bool:
        """Check if provider is available (healthy or degraded)."""
        if not self.health_monitor:
            return True
        return self.health_monitor.is_available


class BaseProvider(ABC):
    """Abstract base class for data providers with health monitoring."""

    def __init__(self, name: str, base_url: str, api_key: str | None = None, timeout: int = 30) -> None:  # noqa: ANN201
        """Initialize the provider with its configuration."""
        self.name = name
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout
        self._session = None
        self._health_monitor: ProviderHealthMonitor | None = None

    @property
    def health_monitor(self) -> ProviderHealthMonitor | None:
        """Get health monitor for this provider."""
        if self._health_monitor is None:
            self._health_monitor = health_registry.get_monitor(self.name)
        return self._health_monitor

    @abstractmethod
    async def fetch_upcoming_matches(self, days_ahead: int = 7, **kwargs: Any) -> list[dict]:  # noqa: ANN003, ANN401
        """Fetch upcoming matches."""
        pass

    @abstractmethod
    async def fetch_live_matches(self, **kwargs: Any) -> list[dict]:  # noqa: ANN003, ANN401
        """Fetch currently live matches."""
        pass

    @abstractmethod
    async def fetch_match_details(self, match_id: str, **kwargs: Any) -> dict:  # noqa: ANN003, ANN401
        """Fetch detailed match data."""
        pass

    @abstractmethod
    async def fetch_odds(self, match_id: str, **kwargs: Any) -> list[dict]:  # noqa: ANN003, ANN401
        """Fetch odds for a match."""
        pass

    async def health_check(self) -> bool:
        """Perform health check on this provider."""
        start = time.time()

        try:
            # Attempt a lightweight health check
            await self._do_health_check()
        except Exception as e:  # noqa: BLE001
            latency = (time.time() - start) * 1000
            if self._health_monitor:
                self._health_monitor.record_failure(str(e))
            return False

        latency = (time.time() - start) * 1000

        if self._health_monitor:
            self._health_monitor.record_success(latency)
        return True

    async def _do_health_check(self) -> None:  # noqa: B027
        """Implement provider-specific health check logic."""
        pass

    def supports_sport(self, sport_code: str) -> bool:
        """Check if this provider supports a sport."""
        return True  # Default to supporting all sports

    @property
    def is_healthy(self) -> bool:
        """Check if provider is currently healthy."""
        if self._health_monitor is None:
            return True
        return self._health_monitor.is_healthy

    @property
    def is_available(self) -> bool:
        """Check if provider is available (healthy or degraded)."""
        if self._health_monitor is None:
            return True
        return self._health_monitor.is_available

    async def close(self) -> None:
        """Clean up resources."""
        if self._session:
            await self._session.close()


class PriorityProviderChain:
    """Chain of providers with priority-based fallback."""

    def __init__(self, providers: list[PriorityProvider]) -> None:  # noqa: ANN201
        """Initialize the provider chain with sorted providers."""
        self.providers = sorted(providers, key=lambda p: p.priority)
        self._max_retries = 3

    async def fetch_with_fallback(
        self, method: str, *args, max_retries: int = 3, use_healthy_only: bool = True, **kwargs,  # noqa: ANN002, ANN003, PLR0912
    ) -> ProviderResult:
        """Execute a fetch method with automatic fallback to alternative providers.

        Args:
            method: Method name to call on providers
            *args: Positional arguments for the method
            max_retries: Maximum retries per provider
            use_healthy_only: Only use providers that are healthy/available
            **kwargs: Keyword arguments for the method

        Returns:
            ProviderResult with success status and data/error

        """
        errors = []

        for provider_wrapper in self.providers:
            # Skip unhealthy providers if required
            if use_healthy_only and not provider_wrapper.is_available():
                logger.debug(f"Skipping unhealthy provider: {provider_wrapper.provider.name}")
                continue

            provider = provider_wrapper.provider

            for _attempt in range(max_retries):
                try:
                    start = datetime.utcnow()  # noqa: DTZ003

                    # Get the method
                    if not hasattr(provider, method):
                        msg = f"Provider {provider.name} doesn't support method {method}"
                        raise ProviderError(msg)  # noqa: TRY401, TRY003

                    method_fn = getattr(provider, method)

                    # Execute with timeout
                    result_data = await asyncio.wait_for(
                        method_fn(*args, **kwargs), timeout=provider.timeout,
                    )

                    latency = (datetime.utcnow() - start).total_seconds() * 1000  # noqa: DTZ003

                    # Record success
                    if provider_wrapper.health_monitor:
                        provider_wrapper.health_monitor.record_success(latency)

                    return ProviderResult(
                        success=True, data=result_data, latency_ms=latency, provider=provider.name,
                    )

                except TimeoutError:
                    error = f"Timeout after {provider.timeout}s"
                    errors.append(f"{provider.name}: {error}")
                    logger.warning(f"Provider {provider.name} timeout: {error}")

                    if provider_wrapper.health_monitor:
                        provider_wrapper.health_monitor.record_failure(error)

                except ProviderRateLimitError as e:
                    errors.append(f"{provider.name}: rate limit - {e}")
                    logger.warning(f"Provider {provider.name} rate limited")

                    if provider_wrapper.health_monitor:
                        provider_wrapper.health_monitor.record_failure(str(e))

                    # Don't retry rate limit errors
                    break

                except ProviderAuthError as e:
                    errors.append(f"{provider.name}: auth - {e}")
                    logger.exception(f"Provider {provider.name} auth error")

                    if provider_wrapper.health_monitor:
                        provider_wrapper.health_monitor.record_failure(str(e))

                    # Don't retry auth errors
                    break

                except ProviderError as e:
                    errors.append(f"{provider.name}: {e}")
                    logger.debug(f"Provider {provider.name} error: {e}")

                    if provider_wrapper.health_monitor:
                        provider_wrapper.health_monitor.record_failure(str(e))

                except Exception as e:
                    errors.append(f"{provider.name}: unexpected - {e}")
                    logger.error(f"Unexpected error from {provider.name}: {e}", exc_info=True)

                    if provider_wrapper.health_monitor:
                        provider_wrapper.health_monitor.record_failure(str(e))

        # All providers failed
        return ProviderResult(success=False, error="; ".join(errors))

    @classmethod
    def from_config(cls, config: dict[str, PriorityProvider]) -> "PriorityProviderChain":
        """Create chain from configuration dictionary."""
        providers = [
            PriorityProvider(provider=prov, priority=prio) for prio, prov in config.items()
        ]
        return cls(providers)


@dataclass
class CachedProviderResult:
    """Result with caching metadata."""

    data: Any
    from_cache: bool = False
    cache_ttl_seconds: int = 300
    cached_at: datetime | None = None
    provider: str = ""

    def is_fresh(self, max_age_seconds: int = 300) -> bool:
        """Check if result is still fresh."""
        if not self.cached_at:
            return False
        age = (datetime.utcnow() - self.cached_at).total_seconds()  # noqa: DTZ003
        return age < max_age_seconds


# Utility function for provider registration
def register_provider_chain(name: str, providers: list[PriorityProvider]) -> PriorityProviderChain:
    """Register a provider chain with the health monitoring system."""
    for provider_wrapper in providers:
        if provider_wrapper.health_monitor:
            health_registry.register(provider_wrapper.health_monitor)

    return PriorityProviderChain(providers)


# Decorator for tracking provider calls
def track_provider_call(provider_attribute: str = "provider"):  # noqa: ANN001, ANN401
    """Track provider calls for health monitoring."""

    def decorator(func):  # noqa: ANN001
        async def wrapper(self, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003, ANN401
            start = time.time()

            try:
                result = await func(self, *args, **kwargs)
            except Exception as e:  # noqa: BLE001
                latency = (time.time() - start) * 1000

                # Record failure
                provider = getattr(self, provider_attribute, None)
                if provider and hasattr(provider, "health_monitor") and provider.health_monitor:
                    provider.health_monitor.record_failure(str(e))

                raise

            latency = (time.time() - start) * 1000

            # Record success
            provider = getattr(self, provider_attribute, None)
            if provider and hasattr(provider, "health_monitor") and provider.health_monitor:
                provider.health_monitor.record_success(latency)

            return result

        return wrapper

    return decorator
