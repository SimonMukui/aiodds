"""Prediction metrics and observability for model serving."""

import time
import logging
from collections import deque
from datetime import datetime, UTC
from dataclasses import dataclass, field
from typing import Any, Deque, Dict, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class PredictionStatus(str, Enum):
    """Status of a prediction request."""
    SUCCESS = "success"
    FAILURE = "failure"
    MODEL_NOT_LOADED = "model_not_loaded"
    INVALID_INPUT = "invalid_input"
    RATE_LIMITED = "rate_limited"


@dataclass
class PredictionRequest:
    """Metadata for a single prediction request."""
    sport: str
    model_version: str
    request_id: str
    timestamp: datetime
    latency_ms: float
    status: PredictionStatus
    features_count: Optional[int] = None
    error_message: Optional[str] = None


@dataclass
class PredictionMetrics:
    """Aggregated metrics for predictions."""
    sport: str
    model_version: str
    total_predictions: int = 0
    successful_predictions: int = 0
    failed_predictions: int = 0
    model_not_loaded: int = 0
    invalid_input: int = 0
    total_latency_ms: float = 0.0
    avg_latency_ms: float = 0.0
    min_latency_ms: float = float('inf')
    max_latency_ms: float = 0.0
    prediction_rates: Dict[PredictionStatus, int] = field(default_factory=dict)
    last_prediction: Optional[datetime] = None
    first_prediction: Optional[datetime] = None

    def update(self, request: PredictionRequest) -> None:
        """Update metrics with a new prediction request."""
        self.total_predictions += 1
        self.prediction_rates[request.status] = self.prediction_rates.get(request.status, 0) + 1

        if request.status == PredictionStatus.SUCCESS:
            self.successful_predictions += 1
        elif request.status == PredictionStatus.MODEL_NOT_LOADED:
            self.model_not_loaded += 1
        elif request.status == PredictionStatus.INVALID_INPUT:
            self.invalid_input += 1

        self.total_latency_ms += request.latency_ms
        self.avg_latency_ms = self.total_latency_ms / self.total_predictions
        self.min_latency_ms = min(self.min_latency_ms, request.latency_ms)
        self.max_latency_ms = max(self.max_latency_ms, request.latency_ms)
        self.last_prediction = request.timestamp

        if self.first_prediction is None:
            self.first_prediction = request.timestamp

    def get_summary(self) -> dict:
        """Get a summary dictionary of metrics."""
        return {
            "sport": self.sport,
            "model_version": self.model_version,
            "total_predictions": self.total_predictions,
            "successful_predictions": self.successful_predictions,
            "failed_predictions": self.failed_predictions,
            "model_not_loaded": self.model_not_loaded,
            "invalid_input": self.invalid_input,
            "success_rate": self.successful_predictions / self.total_predictions
            if self.total_predictions > 0
            else 0.0,
            "avg_latency_ms": round(self.avg_latency_ms, 2)
            if self.total_predictions > 0
            else 0.0,
            "min_latency_ms": round(self.min_latency_ms, 2)
            if self.total_predictions > 0
            else 0.0,
            "max_latency_ms": round(self.max_latency_ms, 2)
            if self.total_predictions > 0
            else 0.0,
            "last_prediction": self.last_prediction.isoformat()
            if self.last_prediction
            else None,
            "first_prediction": self.first_prediction.isoformat()
            if self.first_prediction
            else None,
        }


class PredictionMetricsCollector:
    """Collects and aggregates prediction metrics across sports."""

    # Keep metrics for last 1000 requests per sport (sliding window)
    MAX_HISTORY: int = 1000

    def __init__(self):
        self._metrics: Dict[str, PredictionMetrics] = {}
        self._request_history: Deque[PredictionRequest] = deque(maxlen=self.MAX_HISTORY)

    def get_or_create_metrics(self, sport: str, model_version: str = "v1") -> PredictionMetrics:
        """Get or create metrics for a sport/model combination."""
        key = f"{sport}_{model_version}"
        if key not in self._metrics:
            self._metrics[key] = PredictionMetrics(sport=sport, model_version=model_version)
        return self._metrics[key]

    def record_prediction(self, request: PredictionRequest) -> None:
        """Record a prediction request for metrics tracking."""
        metrics = self.get_or_create_metrics(request.sport, request.model_version)
        metrics.update(request)
        self._request_history.append(request)

    def get_all_metrics(self) -> Dict[str, dict]:
        """Get all aggregated metrics."""
        return {key: metrics.get_summary() for key, metrics in self._metrics.items()}

    def get_healthy_sports(self) -> list[str]:
        """Get list of sports with healthy prediction rates."""
        healthy = []
        for key, metrics in self._metrics.items():
            if metrics.total_predictions > 0:
                success_rate = metrics.successful_predictions / metrics.total_predictions
                if success_rate >= 0.95:
                    healthy.append(metrics.sport)
        return healthy

    def get_metrics_for_sport(self, sport: str) -> Optional[dict]:
        """Get metrics for a specific sport across all model versions."""
        result = {}
        for key, metrics in self._metrics.items():
            if metrics.sport == sport:
                result[metrics.model_version] = metrics.get_summary()
        return result if result else None


# Global instance
_prediction_metrics: Optional[PredictionMetricsCollector] = None


def get_prediction_metrics() -> PredictionMetricsCollector:
    """Get the global prediction metrics collector instance."""
    global _prediction_metrics
    if _prediction_metrics is None:
        _prediction_metrics = PredictionMetricsCollector()
    return _prediction_metrics


def record_prediction_request(
    sport: str,
    model_version: str = "v1",
    status: PredictionStatus = PredictionStatus.SUCCESS,
    latency_ms: float = 0.0,
    features_count: Optional[int] = None,
    error_message: Optional[str] = None,
) -> None:
    """Convenience function to record a prediction request."""
    collector = get_prediction_metrics()
    request = PredictionRequest(
        sport=sport,
        model_version=model_version,
        request_id=f"{sport}_{int(time.time()*1000)}",
        timestamp=datetime.now(UTC),
        latency_ms=latency_ms,
        status=status,
        features_count=features_count,
        error_message=error_message,
    )
    collector.record_prediction(request)