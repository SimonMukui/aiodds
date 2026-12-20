"""Monitoring and performance tracking for the application."""

import time
import logging
from collections import deque
from datetime import datetime, UTC
from typing import Deque, Dict, Optional

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Tracks performance metrics for API requests and model predictions."""

    # Keep last 1000 request timestamps per endpoint (sliding window)
    MAX_HISTORY: int = 1000

    def __init__(self):
        self._request_timestamps: Dict[str, Deque[float]] = {}
        self._endpoint_counts: Dict[str, int] = {}
        self._endpoint_latencies: Dict[str, Deque[float]] = {}

    def record_request(self, endpoint: str, latency_ms: float) -> None:
        """Record a request's latency and count for an endpoint."""
        if endpoint not in self._request_timestamps:
            self._request_timestamps[endpoint] = deque(maxlen=self.MAX_HISTORY)
            self._endpoint_counts[endpoint] = 0
            self._endpoint_latencies[endpoint] = deque(maxlen=self.MAX_HISTORY)

        self._request_timestamps[endpoint].append(time.time())
        self._endpoint_counts[endpoint] += 1
        self._endpoint_latencies[endpoint].append(latency_ms)

    def get_endpoint_stats(self, endpoint: str) -> Optional[dict]:
        """Get statistics for a specific endpoint."""
        if endpoint not in self._endpoint_counts:
            return None

        latencies = self._endpoint_latencies.get(endpoint, deque())
        counts = self._endpoint_counts[endpoint]

        if not latencies:
            return {
                "endpoint": endpoint,
                "total_requests": counts,
                "avg_latency_ms": 0.0,
                "min_latency_ms": 0.0,
                "max_latency_ms": 0.0,
                "requests_per_minute": 0.0,
            }

        avg_latency = sum(latencies) / len(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)

        # Calculate requests per minute (approximate based on timestamps)
        timestamps = list(self._request_timestamps.get(endpoint, deque()))
        rpm = 0.0
        if len(timestamps) > 1:
            time_span = timestamps[-1] - timestamps[0]
            if time_span > 0:
                rpm = len(timestamps) / (time_span / 60.0)

        return {
            "endpoint": endpoint,
            "total_requests": counts,
            "avg_latency_ms": round(avg_latency, 2),
            "min_latency_ms": round(min_latency, 2),
            "max_latency_ms": round(max_latency, 2),
            "requests_per_minute": round(rpm, 2),
        }

    def get_all_stats(self) -> dict:
        """Get all endpoint statistics."""
        return {
            endpoint: self.get_endpoint_stats(endpoint)
            for endpoint in set(list(self._endpoint_counts.keys()) + list(self._request_timestamps.keys()))
        }

    def get_top_slow_endpoints(self, n: int = 10) -> list[tuple[str, float]]:
        """Get the N slowest endpoints by average latency."""
        stats = {}
        for endpoint in self._endpoint_latencies:
            stats[endpoint] = self.get_endpoint_stats(endpoint)

        # Filter out endpoints with no stats and sort by avg_latency_ms descending
        valid_stats = {k: v for k, v in stats.items() if v is not None}
        sorted_endpoints = sorted(valid_stats.items(), key=lambda x: x[1].get("avg_latency_ms", 0), reverse=True)
        return sorted_endpoints[:n]


# Global instance
_performance_monitor: Optional[PerformanceMonitor] = None


def get_performance_monitor() -> PerformanceMonitor:
    """Get the global performance monitor instance."""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor


def record_api_request(endpoint: str, latency_ms: float) -> None:
    """Convenience function to record an API request."""
    get_performance_monitor().record_request(endpoint, latency_ms)


def get_monitoring_stats() -> dict:
    """Get all monitoring statistics."""
    return get_performance_monitor().get_all_stats()


def get_slow_endpoints(n: int = 10) -> list[dict]:
    """Get the N slowest endpoints."""
    top = get_performance_monitor().get_top_slow_endpoints(n)
    return [
        {
            "endpoint": endpoint,
            "avg_latency_ms": stats["avg_latency_ms"],
            "total_requests": stats["total_requests"],
            "requests_per_minute": stats["requests_per_minute"],
        }
        for endpoint, stats in top
    ]