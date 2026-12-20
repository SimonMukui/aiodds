"""Anomaly detection for prediction outliers and model degradation monitoring.

Builds on the existing prediction metrics (app/core/prediction_metrics.py)
and performance monitoring (app/core/monitoring.py) infrastructure to detect
unusual prediction patterns, model degradation, and system anomalies.
"""

import logging
import math
from collections import deque
from datetime import datetime, UTC, timedelta
from dataclasses import dataclass
from enum import Enum
from typing import Any, Deque, Dict, List, Optional

logger = logging.getLogger(__name__)


# --- Anomaly Score & Threshold ---

class AnomalyScore:
    """Represents an anomaly score with interpretation."""

    def __init__(self, score: float, severity: str = "info", description: str = ""):
        self.score = score  # Higher = more anomalous (0.0 to 10.0+)
        self.severity = severity  # "low", "medium", "high", "critical"
        self.description = description

    def __repr__(self):
        return f"AnomalyScore(score={self.score:.2f}, severity='{self.severity}', desc='{self.description}')"


# --- Prediction Anomaly Types ---

class PredictionAnomalyType(str, Enum):
    """Types of prediction anomalies that can be detected."""
    UNUSUAL_PROBABILITY = "unusual_probability"  # Extreme win probability
    HIGH_CONFIDENCE_MISMATCH = "high_confidence_mismatch"  # High confidence but extreme odds
    LATENCY_SPIKE = "latency_spike"  # Unusually slow prediction request
    MODEL_DEGRADATION = "model_degradation"  # Sudden success rate drop
    RATE_ABNORMALITY = "rate_abnormality"  # Unusual request volume pattern
    OUTLIER_LATENCY = "outlier_latency"  # Latency outside normal range


class AnomalySeverity(str, Enum):
    """Severity levels for detected anomalies."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class PredictionAnomaly:
    """A detected prediction anomaly."""
    anomaly_type: PredictionAnomalyType
    severity: AnomalySeverity
    sport: str
    model_version: str
    metric_value: float  # The observed metric
    expected_value: float  # The expected/normal metric
    threshold: float  # The threshold that was exceeded
    message: str  # Human-readable description
    timestamp: datetime
    request_id: Optional[str] = None


# --- Singleton Instance ---

_anomaly_detector: Optional["AnomalyDetector"] = None


def get_anomaly_detector() -> "AnomalyDetector":
    """Get the global anomaly detector instance."""
    global _anomaly_detector
    if _anomaly_detector is None:
        _anomaly_detector = AnomalyDetector()
    return _anomaly_detector


def record_prediction_anomaly(anomaly: PredictionAnomaly) -> None:
    """Convenience function to record a detected anomaly."""
    detector = get_anomaly_detector()
    detector.record_anomaly(anomaly)


# --- Anomaly Detector ---

class AnomalyDetector:
    """Detects anomalies in prediction patterns and model performance."""

    # Sliding window sizes for trend analysis
    PROBABILITY_WINDOW: int = 100
    LATENCY_WINDOW: int = 50
    SUCCESS_RATE_WINDOW: int = 50
    REQUEST_RATE_WINDOW: int = 100

    def __init__(self):
        # Per-sport probability history (sliding window)
        self._probability_history: Dict[str, Deque[float]] = {}
        # Per-sport latency history
        self._latency_history: Dict[str, Deque[float]] = {}
        # Per-sport success rate history
        self._success_rate_history: Dict[str, Deque[float]] = {}
        # Per-sport request rate history (requests per minute)
        self._request_rate_history: Dict[str, Deque[float]] = {}

        # Baseline thresholds (can be calibrated per sport)
        self._probability_threshold: float = 3.0  # z-score threshold for unusual probability
        self._latency_threshold: float = 2.0  # z-score threshold for latency spike
        self._success_rate_degradation: float = 0.10  # 10% drop indicates degradation
        self._request_rate_deviation: float = 2.0  # z-score for rate abnormality

        # Track last alert per anomaly type/sport to avoid flooding
        self._last_alert: Dict[str, datetime] = {}
        self._alert_cooldown: timedelta = timedelta(minutes=5)

    # --- Probability Anomaly Detection ---

    def detect_unusual_probability(
        self,
        sport: str,
        probability: float,
        model_version: str = "v1",
        request_id: Optional[str] = None,
    ) -> Optional[PredictionAnomaly]:
        """Detect unusually extreme win probabilities.

        Extremely high or low home win probabilities (e.g., > 0.95 or < 0.05)
        may indicate model edge cases or data quality issues.
        """
        key = f"{sport}_{model_version}"
        if key not in self._probability_history:
            self._probability_history[key] = deque(maxlen=self.PROBABILITY_WINDOW)

        self._probability_history[key].append(probability)

        if len(self._probability_history[key]) < 10:
            return None  # Not enough data for statistical analysis

        probs = list(self._probability_history[key])
        mean = sum(probs) / len(probs)
        variance = sum((p - mean) ** 2 for p in probs) / len(probs)
        std_dev = math.sqrt(variance) if variance > 0 else 1.0

        # Calculate z-score
        if std_dev > 0:
            z_score = abs(probability - mean) / std_dev
        else:
            z_score = 0.0

        # Check for extremely extreme probabilities
        is_extreme = probability > 0.95 or probability < 0.05
        is_outlier = z_score > self._probability_threshold

        if is_outlier or is_extreme:
            severity = AnomalySeverity.HIGH if z_score > 2.0 else AnomalySeverity.MEDIUM
            threshold_desc = f"z-score > {self._probability_threshold}" if std_dev > 0 else "no variance"

            # Check if this is a new extreme (first time seeing this pattern)
            last_alert_key = f"prob_{key}"
            now = datetime.now(UTC)
            last_alert = self._last_alert.get(last_alert_key)
            if last_alert and now - last_alert < self._alert_cooldown:
                return None  # Suppress during cooldown

            anomaly = PredictionAnomaly(
                anomaly_type=PredictionAnomalyType.UNUSUAL_PROBABILITY,
                severity=severity,
                sport=sport,
                model_version=model_version,
                metric_value=probability,
                expected_value=round(mean, 4),
                threshold=self._probability_threshold,
                message=(
                    f"Unusual {sport} prediction probability: {probability:.4f} "
                    f"(mean: {mean:.4f}, z-score: {z_score:.2f}, {threshold_desc})"
                ),
                timestamp=now,
                request_id=request_id,
            )
            self._last_alert[last_alert_key] = now
            return anomaly

        return None

    # --- Latency Anomaly Detection ---

    def detect_latency_spike(
        self,
        sport: str,
        latency_ms: float,
        model_version: str = "v1",
        request_id: Optional[str] = None,
    ) -> Optional[PredictionAnomaly]:
        """Detect unusually slow prediction requests."""

        key = f"{sport}_{model_version}"
        if key not in self._latency_history:
            self._latency_history[key] = deque(maxlen=self.LATENCY_WINDOW)

        self._latency_history[key].append(latency_ms)

        if len(self._latency_history[key]) < 10:
            return None  # Not enough data

        latencies = list(self._latency_history[key])
        mean = sum(latencies) / len(latencies)
        variance = sum((l - mean) ** 2 for l in latencies) / len(latencies)
        std_dev = math.sqrt(variance) if variance > 0 else 1.0

        if std_dev > 0:
            z_score = (latency_ms - mean) / std_dev
        else:
            z_score = 0.0

        # Also check absolute latency threshold (e.g., > 5 seconds)
        is_abs_slow = latency_ms > 5000  # 5 seconds
        is_z_outlier = z_score > self._latency_threshold

        if is_z_outlier or is_abs_slow:
            severity = AnomalySeverity.HIGH if is_abs_slow else AnomalySeverity.MEDIUM
            last_alert_key = f"latency_{key}"
            now = datetime.now(UTC)
            last_alert = self._last_alert.get(last_alert_key)
            if last_alert and now - last_alert < self._alert_cooldown:
                return None

            anomaly = PredictionAnomaly(
                anomaly_type=PredictionAnomalyType.LATENCY_SPIKE,
                severity=severity,
                sport=sport,
                model_version=model_version,
                metric_value=latency_ms,
                expected_value=round(mean, 2),
                threshold=self._latency_threshold,
                message=(
                    f"Latency spike for {sport} prediction: {latency_ms:.1f}ms "
                    f"(mean: {mean:.1f}ms, z-score: {z_score:.2f})"
                ),
                timestamp=now,
                request_id=request_id,
            )
            self._last_alert[last_alert_key] = now
            return anomaly

        return None

    # --- Model Degradation Detection ---

    def detect_model_degradation(
        self,
        sport: str,
        success_rate: float,
        model_version: str = "v1",
        request_id: Optional[str] = None,
    ) -> Optional[PredictionAnomaly]:
        """Detect sudden model performance degradation.

        A success rate dropping below expected baseline by > 10% indicates
        possible model degradation or data drift.
        """
        key = f"{sport}_{model_version}"
        if key not in self._success_rate_history:
            self._success_rate_history[key] = deque(maxlen=self.SUCCESS_RATE_WINDOW)

        self._success_rate_history[key].append(success_rate)

        if len(self._success_rate_history[key]) < 5:
            return None  # Not enough data

        rates = list(self._success_rate_history[key])
        current_rate = success_rate

        # Calculate running average (excluding current if it's an outlier)
        historical_rates = [r for r in rates if r != current_rate or rates.count(r) > 1]
        if not historical_rates:
            historical_rates = rates

        baseline_rate = sum(historical_rates) / len(historical_rates)

        # Check for degradation (current rate significantly below baseline)
        if baseline_rate > 0 and (baseline_rate - current_rate) / baseline_rate > self._success_rate_degradation:
            # Also check if current rate is very low absolute
            is_critical = current_rate < 0.70
            severity = AnomalySeverity.CRITICAL if is_critical else AnomalySeverity.HIGH

            last_alert_key = f"degradation_{key}"
            now = datetime.now(UTC)
            last_alert = self._last_alert.get(last_alert_key)
            if last_alert and now - last_alert < self._alert_cooldown:
                return None

            anomaly = PredictionAnomaly(
                anomaly_type=PredictionAnomalyType.MODEL_DEGRADATION,
                severity=severity,
                sport=sport,
                model_version=model_version,
                metric_value=current_rate,
                expected_value=round(baseline_rate, 4),
                threshold=self._success_rate_degradation,
                message=(
                    f"Model degradation detected for {sport}: success rate {current_rate:.2%} "
                    f"(baseline: {baseline_rate:.2%}, drop: {(baseline_rate - current_rate)/baseline_rate:.1%})"
                ),
                timestamp=now,
                request_id=request_id,
            )
            self._last_alert[last_alert_key] = now
            return anomaly

        return None

    # --- Rate Abnormality Detection ---

    def detect_rate_abnormality(
        self,
        sport: str,
        requests_per_minute: float,
        model_version: str = "v1",
        request_id: Optional[str] = None,
    ) -> Optional[PredictionAnomaly]:
        """Detect unusual request volume patterns."""

        key = f"{sport}_{model_version}"
        if key not in self._request_rate_history:
            self._request_rate_history[key] = deque(maxlen=self.REQUEST_RATE_WINDOW)

        self._request_rate_history[key].append(requests_per_minute)

        if len(self._request_rate_history[key]) < 10:
            return None  # Not enough data

        rates = list(self._request_rate_history[key])
        mean = sum(rates) / len(rates)
        variance = sum((r - mean) ** 2 for r in rates) / len(rates)
        std_dev = math.sqrt(variance) if variance > 0 else 1.0

        if std_dev > 0:
            z_score = (requests_per_minute - mean) / std_dev
        else:
            z_score = 0.0

        is_abnormal = abs(z_score) > self._request_rate_deviation

        if is_abnormal:
            severity = AnomalySeverity.HIGH if abs(z_score) > 3.0 else AnomalySeverity.MEDIUM

            last_alert_key = f"rate_{key}"
            now = datetime.now(UTC)
            last_alert = self._last_alert.get(last_alert_key)
            if last_alert and now - last_alert < self._alert_cooldown:
                return None

            anomaly = PredictionAnomaly(
                anomaly_type=PredictionAnomalyType.RATE_ABNORMALITY,
                severity=severity,
                sport=sport,
                model_version=model_version,
                metric_value=requests_per_minute,
                expected_value=round(mean, 2),
                threshold=self._request_rate_deviation,
                message=(
                    f"Request rate abnormality for {sport}: {requests_per_minute:.1f} req/min "
                    f"(mean: {mean:.1f} req/min, z-score: {z_score:.2f})"
                ),
                timestamp=now,
                request_id=request_id,
            )
            self._last_alert[last_alert_key] = now
            return anomaly

        return None

    # --- High Confidence Mismatch Detection ---

    def detect_high_confidence_mismatch(
        self,
        sport: str,
        confidence: str,
        probability: float,
        model_version: str = "v1",
        request_id: Optional[str] = None,
    ) -> Optional[PredictionAnomaly]:
        """Detect high confidence predictions with extreme probabilities.

        A high confidence prediction with an extremely skewed probability
        may indicate the model is overconfident in an edge case.
        """
        # Map confidence to numeric score
        confidence_scores = {"low": 1.0, "medium": 2.0, "high": 3.0}
        conf_score = confidence_scores.get(confidence, 1.0)

        # High confidence with probability > 0.9 or < 0.1 is suspicious
        is_extreme_prob = probability > 0.9 or probability < 0.1
        is_high_conf = conf_score >= 3.0

        if is_high_conf and is_extreme_prob:
            severity = AnomalySeverity.MEDIUM

            last_alert_key = f"conf_mismatch_{sport}"
            now = datetime.now(UTC)
            last_alert = self._last_alert.get(last_alert_key)
            if last_alert and now - last_alert < self._alert_cooldown:
                return None

            anomaly = PredictionAnomaly(
                anomaly_type=PredictionAnomalyType.HIGH_CONFIDENCE_MISMATCH,
                severity=severity,
                sport=sport,
                model_version=model_version,
                metric_value=probability,
                expected_value=round(0.5, 4),  # Expected: balanced probability
                threshold=0.9,
                message=(
                    f"High confidence {sport} prediction with extreme probability: "
                    f"confidence={confidence}, probability={probability:.4f}"
                ),
                timestamp=now,
                request_id=request_id,
            )
            self._last_alert[last_alert_key] = now
            return anomaly

        return None

    # --- Batch Detection ---

    def detect_all_anomalies(
        self,
        sport: str,
        probability: Optional[float] = None,
        latency_ms: Optional[float] = None,
        success_rate: Optional[float] = None,
        requests_per_minute: Optional[float] = None,
        confidence: Optional[str] = None,
        model_version: str = "v1",
        request_id: Optional[str] = None,
    ) -> List[PredictionAnomaly]:
        """Detect all applicable anomalies for a prediction request."""

        anomalies: List[PredictionAnomaly] = []

        if probability is not None:
            anomalies.append(
                self.detect_unusual_probability(sport, probability, model_version, request_id)
            )
        if latency_ms is not None:
            anomalies.append(
                self.detect_latency_spike(sport, latency_ms, model_version, request_id)
            )
        if success_rate is not None:
            anomalies.append(
                self.detect_model_degradation(sport, success_rate, model_version, request_id)
            )
        if requests_per_minute is not None:
            anomalies.append(
                self.detect_rate_abnormality(sport, requests_per_minute, model_version, request_id)
            )
        if confidence is not None:
            anomalies.append(
                self.detect_high_confidence_mismatch(sport, confidence, probability, model_version, request_id)
            )

        # Filter out None results
        return [a for a in anomalies if a is not None]

    # --- Reporting ---

    def get_anomaly_summary(self) -> dict:
        """Get summary of all detected anomalies."""
        # This would integrate with a persistent store in production
        # For now, return structural summary
        return {
            "total_anomalies": 0,  # Would be counted from stored anomalies
            "by_type": {},
            "by_severity": {},
            "recent_anomalies": [],
            "healthy_sports": self.get_healthy_sports(),
        }

    def get_healthy_sports(self) -> list[str]:
        """Get list of sports with no critical anomalies."""
        # Placeholder - would check stored anomaly data
        return []

    def reset(self) -> None:
        """Reset all detector state (useful for testing/new deployments)."""
        self._probability_history.clear()
        self._latency_history.clear()
        self._success_rate_history.clear()
        self._request_rate_history.clear()
        self._last_alert.clear()