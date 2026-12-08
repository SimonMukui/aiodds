"""Provider health monitoring system for data source reliability."""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
import asyncio
import logging
import json
from enum import Enum as PyEnum

logger = logging.getLogger(__name__)


class ProviderStatus(PyEnum):
    """Status of a data provider."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"
    MAINTENANCE = "maintenance"


@dataclass
class HealthCheckResult:
    """Result of a health check."""
    provider_name: str
    status: ProviderStatus
    latency_ms: float
    last_success: Optional[datetime]
    consecutive_failures: int
    total_checks: int
    success_rate: float
    error_message: Optional[str] = None
    checked_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "provider_name": self.provider_name,
            "status": self.status.value,
            "latency_ms": self.latency_ms,
            "last_success": self.last_success.isoformat() if self.last_success else None,
            "consecutive_failures": self.consecutive_failures,
            "total_checks": self.total_checks,
            "success_rate": self.success_rate,
            "error_message": self.error_message,
            "checked_at": self.checked_at.isoformat(),
        }


@dataclass
class ProviderHealthConfig:
    """Configuration for provider health monitoring."""
    provider_name: str
    check_interval_seconds: int = 60
    timeout_seconds: int = 10
    failure_threshold: int = 3
    degraded_threshold: int = 2
    success_rate_threshold: float = 0.95
    latency_threshold_ms: float = 5000  # 5 seconds
    max_consecutive_failures: int = 5
    auto_disable_after_failures: int = 10
    notification_email: Optional[str] = None


class ProviderHealthMonitor:
    """Monitors health of data providers with configurable thresholds."""

    def __init__(self, config: Optional[ProviderHealthConfig] = None):
        self.config = config or ProviderHealthConfig(provider_name="default")
        self._status = ProviderStatus.HEALTHY
        self._last_check: Optional[datetime] = None
        self._last_success: Optional[datetime] = None
        self._consecutive_failures = 0
        self._total_checks = 0
        self._successful_checks = 0
        self._errors: List[str] = []
        self._last_latency_ms = 0.0
        self._check_callbacks: List[Callable[[HealthCheckResult], None]] = []

    @property
    def status(self) -> ProviderStatus:
        """Current provider status."""
        return self._status

    @property
    def last_check(self) -> Optional[datetime]:
        return self._last_check

    @property
    def last_success(self) -> Optional[datetime]:
        return self._last_success

    @property
    def consecutive_failures(self) -> int:
        return self._consecutive_failures

    @property
    def total_checks(self) -> int:
        return self._total_checks

    @property
    def success_rate(self) -> float:
        if self._total_checks == 0:
            return 1.0
        return self._successful_checks / self._total_checks

    @property
    def latency_ms(self) -> float:
        return self._last_latency_ms

    def register_callback(self, callback: Callable[[HealthCheckResult], None]) -> None:
        """Register a callback to be called on status changes."""
        self._check_callbacks.append(callback)

    def _evaluate_status(self) -> ProviderStatus:
        """Evaluate and return current status based on metrics."""
        if self._consecutive_failures >= self.config.auto_disable_after_failures:
            return ProviderStatus.UNAVAILABLE

        if self._consecutive_failures >= self.config.failure_threshold:
            return ProviderStatus.UNAVAILABLE

        if self._consecutive_failures >= self.config.degraded_threshold:
            return ProviderStatus.DEGRADED

        if self._last_latency_ms > self.config.latency_threshold_ms:
            return ProviderStatus.DEGRADED

        if self.success_rate < self.config.success_rate_threshold:
            return ProviderStatus.DEGRADED

        return ProviderStatus.HEALTHY

    def record_success(self, latency_ms: float) -> HealthCheckResult:
        """Record a successful check."""
        self._last_check = datetime.utcnow()
        self._last_success = datetime.utcnow()
        self._consecutive_failures = 0
        self._total_checks += 1
        self._successful_checks += 1
        self._last_latency_ms = latency_ms
        self._errors.clear()

        result = self._create_result()
        return result

    def record_failure(self, error_message: str) -> HealthCheckResult:
        """Record a failed check."""
        self._last_check = datetime.utcnow()
        self._consecutive_failures += 1
        self._total_checks += 1
        self._errors.append(error_message)
        if len(self._errors) > 100:
            self._errors = self._errors[-100:]  # Keep last 100 errors

        result = self._create_result()
        return result

    def _create_result(self) -> HealthCheckResult:
        """Create health check result."""
        new_status = self._evaluate_status()
        status_changed = new_status != self._status

        if status_changed:
            logger.warning(
                f"Provider {self.config.provider_name} status changed: "
                f"{self._status.value} -> {new_status.value}"
            )
            self._status = new_status

            # Call registered callbacks
            for callback in self._check_callbacks:
                try:
                    callback(self._get_current_result())
                except Exception as e:
                    logger.error(f"Error in health check callback: {e}")

        return self._get_current_result()

    def _get_current_result(self) -> HealthCheckResult:
        """Get current health check result."""
        return HealthCheckResult(
            provider_name=self.config.provider_name,
            status=self._status,
            latency_ms=self._last_latency_ms,
            last_success=self._last_success,
            consecutive_failures=self._consecutive_failures,
            total_checks=self._total_checks,
            success_rate=self.success_rate,
            error_message=self._errors[-1] if self._errors else None,
        )

    @property
    def is_healthy(self) -> bool:
        """Check if provider is healthy."""
        return self._status == ProviderStatus.HEALTHY

    @property
    def is_available(self) -> bool:
        """Check if provider is available (healthy or degraded)."""
        return self._status in (ProviderStatus.HEALTHY, ProviderStatus.DEGRADED)

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "provider_name": self.config.provider_name,
            "status": self._status.value,
            "last_check": self._last_check.isoformat() if self._last_check else None,
            "last_success": self._last_success.isoformat() if self._last_success else None,
            "consecutive_failures": self._consecutive_failures,
            "total_checks": self._total_checks,
            "successful_checks": self._successful_checks,
            "success_rate": self.success_rate,
            "latency_ms": self._last_latency_ms,
            "errors": self._errors[-10:],  # Last 10 errors
        }


class HealthMonitorRegistry:
    """Registry for all provider health monitors."""

    def __init__(self):
        self._monitors: Dict[str, ProviderHealthMonitor] = {}
        self._global_checks: Dict[str, datetime] = {}

    def register(self, monitor: ProviderHealthMonitor) -> None:
        """Register a health monitor."""
        self._monitors[monitor.config.provider_name] = monitor
        logger.info(f"Registered health monitor for {monitor.config.provider_name}")

    def get_monitor(self, provider_name: str) -> Optional[ProviderHealthMonitor]:
        """Get health monitor for a provider."""
        return self._monitors.get(provider_name)

    def get_all_monitors(self) -> List[ProviderHealthMonitor]:
        """Get all registered monitors."""
        return list(self._monitors.values())

    def get_healthy_providers(self) -> List[str]:
        """Get list of healthy provider names."""
        return [
            name for name, monitor in self._monitors.items()
            if monitor.status == ProviderStatus.HEALTHY
        ]

    def get_available_providers(self) -> List[str]:
        """Get list of available provider names (healthy or degraded)."""
        return [
            name for name, monitor in self._monitors.items()
            if monitor.is_available
        ]

    def get_unhealthy_providers(self) -> List[str]:
        """Get list of unhealthy provider names."""
        return [
            name for name, monitor in self._monitors.items()
            if not monitor.is_available
        ]

    def should_check(self, provider_name: str) -> bool:
        """Check if provider should be checked now."""
        if provider_name not in self._global_checks:
            return True

        last_check = self._global_checks.get(provider_name)
        with open("/dev/null", "w") as f:  # Placeholder for actual timing
            pass
        return True  # Always check for simplicity in this implementation

    def mark_checked(self, provider_name: str) -> None:
        """Mark that provider was checked."""
        self._global_checks[provider_name] = datetime.utcnow()

    def get_status_summary(self) -> dict:
        """Get summary of all provider statuses."""
        healthy = sum(1 for m in self._monitors.values() if m.status == ProviderStatus.HEALTHY)
        degraded = sum(1 for m in self._monitors.values() if m.status == ProviderStatus.DEGRADED)
        unavailable = sum(1 for m in self._monitors.values() if m.status == ProviderStatus.UNAVAILABLE)
        maintenance = sum(1 for m in self._monitors.values() if m.status == ProviderStatus.MAINTENANCE)

        return {
            "total_providers": len(self._monitors),
            "healthy": healthy,
            "degraded": degraded,
            "unavailable": unavailable,
            "maintenance": maintenance,
            "overall_status": (
                "healthy" if unavailable == 0 and degraded == 0
                else "degraded" if unavailable == 0
                else "unavailable"
            ),
            "providers": {
                name: m.status.value for name, m in self._monitors.items()
            },
            "last_updated": datetime.utcnow().isoformat(),
        }

    def to_dict(self) -> dict:
        """Serialize all monitors to dictionary."""
        return {
            monitor.config.provider_name: monitor.to_dict()
            for monitor in self._monitors.values()
        }


# Global registry instance
health_registry = HealthMonitorRegistry()


def get_health_registry() -> HealthMonitorRegistry:
    """Get global health registry."""
    return health_registry


# Provider health check decorator
def health_check(monitor_name: Optional[str] = None):
    """
    Decorator to automatically track provider health for a function.

    Usage:
        @health_check("my_provider")
        async def fetch_data():
            ...
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            registry = get_health_registry()
            provider_name = monitor_name or func.__name__

            monitor = registry.get_monitor(provider_name)
            if not monitor:
                return await func(*args, **kwargs)

            import time
            start = time.time()

            try:
                result = await func(*args, **kwargs)
                latency = (time.time() - start) * 1000
                monitor.record_success(latency)
                return result
            except Exception as e:
                monitor.record_failure(str(e))
                raise

        return wrapper
    return decorator


class ProviderHealthTracker:
    """
    Higher-level tracker that combines health monitoring with provider abstraction.
    Used by data provider implementations.
    """

    def __init__(self, provider_name: str, config: Optional[ProviderHealthConfig] = None):
        self.monitor = ProviderHealthMonitor(
            config or ProviderHealthConfig(provider_name=provider_name)
        )
        get_health_registry().register(self.monitor)

    def should_try_provider(self, priority: int = 0) -> bool:
        """Check if we should attempt to use this provider based on health."""
        if self.monitor.is_healthy:
            return True

        # Degraded providers can still be used but with lower priority
        if self.monitor.status == ProviderStatus.DEGRADED and priority > 0:
            return True

        return False

    def get_healthy_providers(self, providers: List) -> List:
        """Filter list of providers to only healthy ones."""
        return [
            p for p in providers
            if get_health_registry().get_monitor(p) and self.should_try_provider(p)
        ]

    def get_provider_priority(self, provider_name: str) -> int:
        """
        Get priority for a provider based on health.
        Lower number = higher priority.
        Degraded providers get lower priority.
        """
        monitor = get_health_registry().get_monitor(provider_name)
        if not monitor:
            return 0

        if monitor.status == ProviderStatus.HEALTHY:
            return 0
        elif monitor.status == ProviderStatus.DEGRADED:
            return 10
        else:
            return 100  # Don't use