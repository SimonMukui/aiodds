"""Provider health monitoring and metrics."""
from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Callable, Awaitable
from uuid import UUID
import asyncio
import logging
import time

from app.core.providers.base_provider import SportProvider
from app.core.providers import ProviderManager, HistoricalProvider, LiveProvider, OddsProvider
from app.core.sport_registry import SportCode

logger = logging.getLogger(__name__)


class HealthStatus(Enum):
    """Provider health status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class HealthCheckResult:
    """Result of a health check."""
    provider_name: str
    sport: Optional[SportCode]
    status: HealthStatus
    latency_ms: float
    timestamp: datetime
    error: Optional[str] = None
    details: Dict = field(default_factory=dict)


@dataclass
class ProviderMetrics:
    """Metrics for a provider."""
    provider_name: str
    sport: Optional[SportCode]
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_latency_ms: float = 0.0
    last_success: Optional[datetime] = None
    last_failure: Optional[datetime] = None
    last_error: Optional[str] = None
    consecutive_failures: int = 0
    consecutive_successes: int = 0

    @property
    def success_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.successful_requests / self.total_requests

    @property
    def avg_latency_ms(self) -> float:
        if self.successful_requests == 0:
            return 0.0
        return self.total_latency_ms / self.successful_requests


class HealthChecker:
    """Health checker for providers."""

    def __init__(
        self,
        provider_manager: ProviderManager,
        check_interval_seconds: int = 60,
        timeout_seconds: float = 10.0,
        failure_threshold: int = 3,
        success_threshold: int = 2,
    ):
        self.provider_manager = provider_manager
        self.check_interval = check_interval_seconds
        self.timeout = timeout_seconds
        self.failure_threshold = failure_threshold
        self.success_threshold = success_threshold

        self._metrics: Dict[str, ProviderMetrics] = {}
        self._health_status: Dict[str, HealthStatus] = {}
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._callbacks: List[Callable[[HealthCheckResult], Awaitable[None]]] = []

    def register_callback(self, callback: Callable[[HealthCheckResult], Awaitable[None]]) -> None:
        """Register a callback for health status changes."""
        self._callbacks.append(callback)

    async def start(self) -> None:
        """Start health checking."""
        if self._running:
            return

        self._running = True
        self._task = asyncio.create_task(self._health_check_loop())
        logger.info("Provider health checker started")

    async def stop(self) -> None:
        """Stop health checking."""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Provider health checker stopped")

    async def _health_check_loop(self) -> None:
        """Main health check loop."""
        while self._running:
            try:
                await self.check_all_providers()
            except Exception as e:
                logger.error(f"Health check loop error: {e}")

            await asyncio.sleep(self.check_interval)

    async def check_all_providers(self) -> List[HealthCheckResult]:
        """Check health of all registered providers."""
        results = []

        for sport in SportCode:
            providers = self.provider_manager.get_providers_for_sport(sport)
            for provider in providers:
                result = await self._check_provider(provider, sport)
                results.append(result)

        return results

    async def _check_provider(
        self, provider: BaseProvider, sport: SportCode
    ) -> HealthCheckResult:
        """Check a single provider."""
        key = f"{provider.provider_name}:{sport.value}"
        start_time = time.perf_counter()

        try:
            # Run health check with timeout
            healthy = await asyncio.wait_for(
                provider.health_check(sport),
                timeout=self.timeout,
            )

            latency_ms = (time.perf_counter() - start_time) * 1000

            if healthy:
                status = HealthStatus.HEALTHY
                error = None
            else:
                status = HealthStatus.UNHEALTHY
                error = "Health check returned False"

        except asyncio.TimeoutError:
            latency_ms = self.timeout * 1000
            status = HealthStatus.UNHEALTHY
            error = f"Timeout after {self.timeout}s"
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000
            status = HealthStatus.UNHEALTHY
            error = str(e)

        result = HealthCheckResult(
            provider_name=provider.provider_name,
            sport=sport,
            status=status,
            latency_ms=latency_ms,
            timestamp=datetime.utcnow(),
            error=error,
        )

        # Update metrics
        self._update_metrics(key, result)

        # Check for status change
        previous_status = self._health_status.get(key)
        if previous_status != status:
            logger.info(
                f"Provider {key} status changed: {previous_status} -> {status}"
            )
            self._health_status[key] = status
            # Notify callbacks
            for callback in self._callbacks:
                try:
                    await callback(result)
                except Exception as e:
                    logger.error(f"Health callback error: {e}")

        return result

    def _update_metrics(self, key: str, result: HealthCheckResult) -> None:
        """Update provider metrics."""
        if key not in self._metrics:
            self._metrics[key] = ProviderMetrics(
                provider_name=result.provider_name,
                sport=result.sport,
            )

        metrics = self._metrics[key]
        metrics.total_requests += 1

        if result.status == HealthStatus.HEALTHY:
            metrics.successful_requests += 1
            metrics.total_latency_ms += result.latency_ms
            metrics.last_success = result.timestamp
            metrics.consecutive_successes += 1
            metrics.consecutive_failures = 0
        else:
            metrics.failed_requests += 1
            metrics.last_failure = result.timestamp
            metrics.last_error = result.error
            metrics.consecutive_failures += 1
            metrics.consecutive_successes = 0

    def get_metrics(self, provider_name: str = None, sport: SportCode = None) -> List[ProviderMetrics]:
        """Get metrics for providers."""
        results = list(self._metrics.values())

        if provider_name:
            results = [m for m in results if m.provider_name == provider_name]
        if sport:
            results = [m for m in results if m.sport == sport]

        return results

    def get_health_status(self, provider_name: str = None, sport: SportCode = None) -> Dict[str, HealthStatus]:
        """Get current health status."""
        result = {}
        for key, status in self._health_status.items():
            p_name, s_value = key.split(":", 1)
            if provider_name and p_name != provider_name:
                continue
            if sport and s_value != sport.value:
                continue
            result[key] = status
        return result

    def is_provider_healthy(self, provider_name: str, sport: SportCode) -> bool:
        """Check if a provider is healthy."""
        key = f"{provider_name}:{sport.value}"
        return self._health_status.get(key) == HealthStatus.HEALTHY

    def get_best_provider(self, sport: SportCode, provider_type: type = None) -> Optional[BaseProvider]:
        """Get the best healthy provider for a sport."""
        providers = self.provider_manager.get_providers_for_sport(sport)

        # Filter by type if specified
        if provider_type:
            providers = [p for p in providers if isinstance(p, provider_type)]

        # Filter healthy providers
        healthy = [p for p in providers if self.is_provider_healthy(p.provider_name, sport)]

        if not healthy:
            # Fall back to any provider if none healthy
            healthy = providers

        if not healthy:
            return None

        # Return highest priority healthy provider
        return healthy[0]


class ProviderMetricsCollector:
    """Collects and aggregates provider metrics."""

    def __init__(self, health_checker: HealthChecker):
        self.health_checker = health_checker

    def get_summary(self) -> Dict:
        """Get metrics summary."""
        metrics = self.health_checker.get_metrics()

        total_requests = sum(m.total_requests for m in metrics)
        total_success = sum(m.successful_requests for m in metrics)
        total_failed = sum(m.failed_requests for m in metrics)

        by_provider: Dict[str, Dict] = {}
        by_sport: Dict[str, Dict] = {}

        for m in metrics:
            # By provider
            if m.provider_name not in by_provider:
                by_provider[m.provider_name] = {
                    "total_requests": 0,
                    "successful": 0,
                    "failed": 0,
                    "avg_latency_ms": 0,
                }
            by_provider[m.provider_name]["total_requests"] += m.total_requests
            by_provider[m.provider_name]["successful"] += m.successful_requests
            by_provider[m.provider_name]["failed"] += m.failed_requests

            # By sport
            sport_key = m.sport.value if m.sport else "all"
            if sport_key not in by_sport:
                by_sport[sport_key] = {
                    "total_requests": 0,
                    "successful": 0,
                    "failed": 0,
                    "avg_latency_ms": 0,
                }
            by_sport[sport_key]["total_requests"] += m.total_requests
            by_sport[sport_key]["successful"] += m.successful_requests
            by_sport[sport_key]["failed"] += m.failed_requests

        # Calculate averages
        for p in by_provider.values():
            if p["successful"] > 0:
                # Need to find actual latencies
                provider_metrics = [m for m in metrics if m.provider_name == list(by_provider.keys())[list(by_provider.values()).index(p)]]
                p["avg_latency_ms"] = sum(m.avg_latency_ms for m in provider_metrics) / len(provider_metrics)

        for s in by_sport.values():
            if s["successful"] > 0:
                sport_metrics = [m for m in metrics if (m.sport.value if m.sport else "all") == list(by_sport.keys())[list(by_sport.values()).index(s)]]
                s["avg_latency_ms"] = sum(m.avg_latency_ms for m in sport_metrics) / len(sport_metrics)

        return {
            "total_requests": total_requests,
            "total_successful": total_success,
            "total_failed": total_failed,
            "overall_success_rate": total_success / total_requests if total_requests > 0 else 0,
            "by_provider": by_provider,
            "by_sport": by_sport,
            "timestamp": datetime.utcnow().isoformat(),
        }


# Global health checker instance
_health_checker: Optional[HealthChecker] = None


def get_health_checker(provider_manager: ProviderManager = None) -> HealthChecker:
    """Get or create global health checker."""
    global _health_checker
    if _health_checker is None and provider_manager is not None:
        _health_checker = HealthChecker(provider_manager)
    return _health_checker


async def start_health_checker(provider_manager: ProviderManager) -> HealthChecker:
    """Start the global health checker."""
    global _health_checker
    _health_checker = HealthChecker(provider_manager)
    await _health_checker.start()
    return _health_checker


async def stop_health_checker() -> None:
    """Stop the global health checker."""
    global _health_checker
    if _health_checker:
        await _health_checker.stop()
        _health_checker = None