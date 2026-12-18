"""Model validation and backtesting pipeline for AIOdds.

Evaluates trained models on holdout sets (train/val/test) and computes
performance metrics. Integrates with the training pipeline infrastructure.
Supports both binary and multi-class classification with proper
fallback handling when sklearn is unavailable.

Architecture: Three independent sport-specific systems (basketball, cricket,
volleyball) with shared evaluation utilities but independent schemas and
target definitions.
"""

import sys
import os
import random
import math
from typing import Any, Dict, List, Optional, Tuple

# Add project root to path so we can import training_config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestration.training_config import BASKETBALL_CONFIG, CRICKET_CONFIG, VOLLEYBALL_CONFIG, default_config, set_seed  # type: ignore[no-redef]


# ---------------------------------------------------------------------------
# Metric computation
# ---------------------------------------------------------------------------

def _compute_accuracy(y_true: List[int], y_pred: List[int]) -> float:
    """Compute accuracy: correct / total."""
    if len(y_true) == 0:
        return 0.0
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"Mismatched lengths: y_true={len(y_true)}, y_pred={len(y_pred)}"
        )
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    return float(correct) / len(y_true)


def _compute_precision(y_true: List[int], y_pred: List[int], average: str = "binary") -> float:
    """Compute precision. average='binary', 'macro', or 'micro'."""
    if len(y_true) == 0:
        return 0.0
    if average == "binary":
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
        return float(tp) / (tp + fp) if (tp + fp) > 0 else 0.0
    elif average == "macro":
        # Compute for each class and average
        classes = set(y_true) | set(y_pred)
        if not classes:
            return 0.0
        precisions = []
        for c in classes:
            tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
            fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
            prec = float(tp) / (tp + fp) if (tp + fp) > 0 else 0.0
            precisions.append(prec)
        return float(sum(precisions)) / len(precisions)
    elif average == "micro":
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == p)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != p)
        return float(tp) / (tp + fp) if (tp + fp) > 0 else 0.0
    else:
        raise ValueError(f"Unknown average type: {average}")


def _compute_recall(y_true: List[int], y_pred: List[int], average: str = "binary") -> float:
    """Compute recall. average='binary', 'macro', or 'micro'."""
    if len(y_true) == 0:
        return 0.0
    if average == "binary":
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
        return float(tp) / (tp + fn) if (tp + fn) > 0 else 0.0
    elif average == "macro":
        classes = set(y_true) | set(y_pred)
        if not classes:
            return 0.0
        recalls = []
        for c in classes:
            tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
            fn = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
            rec = float(tp) / (tp + fn) if (tp + fn) > 0 else 0.0
            recalls.append(rec)
        return float(sum(recalls)) / len(recalls)
    elif average == "micro":
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == p)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t != p)
        return float(tp) / (tp + fn) if (tp + fn) > 0 else 0.0
    else:
        raise ValueError(f"Unknown average type: {average}")


def _compute_f1(y_true: List[int], y_pred: List[int], average: str = "binary") -> float:
    """Compute F1 score. average='binary', 'macro', or 'micro'."""
    prec = _compute_precision(y_true, y_pred, average=average)
    rec = _compute_recall(y_true, y_pred, average=average)
    if prec + rec == 0:
        return 0.0
    return float(2 * prec * rec) / (prec + rec)


def _compute_log_loss(y_true: List[int], y_prob: List[float]) -> float:
    """Compute binary log loss (cross-entropy)."""
    if len(y_true) == 0 or len(y_prob) == 0:
        return float("inf")
    if len(y_true) != len(y_prob):
        raise ValueError(
            f"Mismatched lengths: y_true={len(y_true)}, y_prob={len(y_prob)}"
        )
    # Clip probabilities to avoid log(0)
    eps = 1e-15
    y_prob_clipped = [max(min(p, 1.0 - eps), eps) for p in y_prob]
    losses = []
    for t, p in zip(y_true, y_prob_clipped):
        if t == 1:
            losses.append(-math.log(p))
        else:
            losses.append(-math.log(1.0 - p))
    return float(sum(losses)) / len(losses)


def _compute_brier_score(y_true: List[int], y_prob: List[float]) -> float:
    """Compute Brier score: mean squared error of probabilities."""
    if len(y_true) == 0 or len(y_prob) == 0:
        return float("inf")
    if len(y_true) != len(y_prob):
        raise ValueError(
            f"Mismatched lengths: y_true={len(y_true)}, y_prob={len(y_prob)}"
        )
    return float(sum((p - t) ** 2 for p, t in zip(y_prob, y_true)) / len(y_true))


def _compute_roc_auc_manual(y_true: List[int], y_prob: List[float]) -> float:
    """Compute ROC AUC manually using Mann-Whitney / trapezoidal rule.

    Handles tied prediction scores correctly.
    Returns 0.5 if only one class is present in y_true.
    """
    if len(y_true) == 0 or len(y_prob) == 0:
        return 0.5

    pos_count = sum(1 for t in y_true if t == 1)
    neg_count = sum(1 for t in y_true if t == 0)

    if pos_count == 0 or neg_count == 0:
        # Only one class present — ROC AUC is undefined; return 0.5 (random)
        return 0.5

    # Sort by probability descending; for ties, keep stable order
    pairs = sorted(zip(y_prob, y_true), key=lambda x: x[0], reverse=True)

    # Sum 1-indexed ranks of positive samples
    # For ties, we use the average rank approach: find ranks and average
    rank_sum = 0
    ties_tracker: Dict[float, List[int]] = {}
    for i, (_, t) in enumerate(pairs):
        if t == 1:
            rank_sum += (i + 1)
            prob = pairs[i][0]
            if prob not in ties_tracker:
                ties_tracker[prob] = []
            ties_tracker[prob].append(i + 1)  # 1-indexed ranks

    # Average ranks for ties
    # Actually, the simpler approach: compute AUC as probability that
    # a random positive ranks higher than a random negative
    # With ties, we count 0.5 for ties

    # Faster approach: count pairwise comparisons
    pos_scores = [p for p, t in pairs if t == 1]
    neg_scores = [p for p, t in pairs if t == 0]

    concordant = 0
    discordant = 0
    tied = 0

    for ps in pos_scores:
        for ns in neg_scores:
            if ps > ns:
                concordant += 1
            elif ps < ns:
                discordant += 1
            else:
                tied += 1

    total_pairs = pos_count * neg_count
    # AUC = (concordant + 0.5 * tied) / total_pairs
    if total_pairs == 0:
        return 0.5
    auc = (concordant + 0.5 * tied) / total_pairs
    return float(max(0.0, min(1.0, auc)))


def compute_metrics(
    y_true: List[int],
    y_pred: List[int],
    y_prob: List[float] = None,
    task: str = "binary",
) -> Dict[str, float]:
    """Compute classification metrics for model evaluation.

    Supports binary and multi-class classification.

    Parameters
    ----------
    y_true : List[int]
        Ground truth labels (0 or 1 for binary, 0..K-1 for multi-class).
    y_pred : List[int]
        Predicted labels (0 or 1 for binary, 0..K-1 for multi-class).
    y_prob : List[float], optional
        Predicted probabilities for the positive/winning class.
        For binary: probability of class 1.
        For multi-class: probability of the predicted/true class.
    task : str, default "binary"
        Either "binary" or "multi".

    Returns
    -------
    Dict[str, float]
        Computed metrics. Undefined metrics are omitted (not set to 0).
    """
    # Input validation
    if len(y_true) == 0:
        # Empty dataset — return minimal metrics
        return {"accuracy": 0.0}

    if len(y_true) != len(y_pred):
        raise ValueError(
            f"Mismatched lengths: y_true={len(y_true)}, y_pred={len(y_pred)}"
        )

    if task not in ("binary", "multi"):
        raise ValueError(f"Unknown task type: {task}. Must be 'binary' or 'multi'.")

    # Determine number of classes
    classes = sorted(set(y_true) | set(y_pred))

    if task == "binary" and len(classes) == 1:
        # Single-class dataset
        return {
            "accuracy": 1.0 if classes[0] == y_true[0] else 0.0,
            "note": "Single class in dataset — ROC AUC and other metrics undefined",
        }

    if task == "binary" and len(classes) == 2:
        return _compute_binary_metrics(y_true, y_pred, y_prob)

    # Multi-class path
    return _compute_multi_class_metrics(y_true, y_pred, y_prob, classes)


def _compute_binary_metrics(
    y_true: List[int],
    y_pred: List[int],
    y_prob: List[float] = None,
) -> Dict[str, float]:
    """Compute metrics for binary classification."""
    accuracy = _compute_accuracy(y_true, y_pred)
    precision = _compute_precision(y_true, y_pred, average="binary")
    recall = _compute_recall(y_true, y_pred, average="binary")
    f1 = _compute_f1(y_true, y_pred, average="binary")

    result: Dict[str, float] = {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }

    if y_prob is not None and len(y_prob) > 0:
        # Check both classes are represented
        if sum(1 for t in y_true if t == 1) > 0 and sum(1 for t in y_true if t == 0) > 0:
            result["roc_auc"] = _compute_roc_auc_manual(y_true, y_prob)
        else:
            result["roc_auc"] = 0.5  # Only one class — return 0.5 with note
            result["roc_auc_note"] = "Only one class present in y_true"

    if y_prob is not None and len(y_prob) > 0:
        result["log_loss"] = _compute_log_loss(y_true, y_prob)

    result["brier_score"] = _compute_brier_score(y_true, y_prob)  # type: ignore[assignment]

    return result


def _compute_multi_class_metrics(
    y_true: List[int],
    y_pred: List[int],
    y_prob: List[float] = None,
    classes: List[int] = None,
) -> Dict[str, float]:
    """Compute metrics for multi-class classification."""
    if classes is None:
        classes = sorted(set(y_true) | set(y_pred))

    accuracy = _compute_accuracy(y_true, y_pred)

    # Macro precision, recall, F1
    macro_precision = _compute_precision(y_true, y_pred, average="macro")
    macro_recall = _compute_recall(y_true, y_pred, average="macro")
    macro_f1 = _compute_f1(y_true, y_pred, average="macro")

    result: Dict[str, float] = {
        "accuracy": accuracy,
        "macro_precision": macro_precision,
        "macro_recall": macro_recall,
        "macro_f1": macro_f1,
    }

    if y_prob is not None and len(y_prob) > 0:
        # Multi-class log loss — requires probability per class
        # If y_prob is provided as single probabilities, compute per-class
        # and use one-vs-rest approach
        result["macro_log_loss"] = _compute_multi_log_loss(y_true, y_prob, classes)

        result["macro_brier_score"] = _compute_multi_brier_score(
            y_true, y_prob, classes
        )

    return result


def _compute_multi_log_loss(y_true: List[int], y_prob: List[float], classes: List[int]) -> float:
    """Compute multi-class log loss (cross-entropy).

    For binary y_prob (single probability), converts to one-vs-rest probabilities
    across the given classes.
    """
    if len(y_true) == 0:
        return float("inf")

    n_classes = len(classes)
    # If y_prob is a single probability per sample, convert to distribution
    # over classes using softmax-like approach based on the provided probability
    total_loss = 0.0
    eps = 1e-15

    for i, true_label in enumerate(y_true):
        # Get the probability assigned to the true class
        prob_true_class = y_prob[i] if n_classes == 1 else _prob_for_class(
            y_prob[i], n_classes, classes[i], eps
        )
        total_loss -= math.log(max(prob_true_class, eps))

    return float(total_loss / len(y_true))


def _prob_for_class(prob: float, n_classes: int, true_class_idx: int, eps: float) -> float:
    """Allocate probability mass across classes for log loss computation.

    Simple allocation: the given prob goes to the true class, remaining mass
    is distributed equally among the other classes.
    """
    if n_classes <= 1:
        return prob
    # prob is the model's confidence in the true class
    # distribute (1 - prob) equally among other classes
    mass_to_true = max(min(prob, 1.0 - eps), eps)
    mass_to_others = 1.0 - mass_to_true
    other_mass = mass_to_others / (n_classes - 1) if n_classes > 1 else 0.0
    # true_class gets mass_to_true + other_mass (since it also receives the
    # small share from the "other" distribution — actually no, true_class
    # already has mass_to_true, so we just return that)
    return mass_to_true


def _compute_multi_brier_score(y_true: List[int], y_prob: List[float], classes: List[int]) -> float:
    """Compute multi-class Brier score.

    For binary y_prob (single probability per sample), computes Brier against
    the true class in one-vs-rest fashion.
    """
    if len(y_true) == 0:
        return float("inf")

    n_classes = len(classes)
    total_squared_error = 0.0

    for i, true_label in enumerate(y_true):
        # Get probability assigned to the true class
        prob_true_class = _prob_for_class(y_prob[i], n_classes, true_label, 1e-15)
        # True label is 1 for the correct class, 0 otherwise
        target = 1.0  # We're evaluating the probability of the true class
        total_squared_error += (y_prob[i] - target) ** 2  # type: ignore[assignment]

    return float(total_squared_error / len(y_true))


# ---------------------------------------------------------------------------
# Baseline strategies
# ---------------------------------------------------------------------------

class BaselineResult:
    """Result container for a baseline evaluation."""

    def __init__(
        self,
        status: str,
        sport: str,
        test_count: int,
        metrics: Dict[str, float],
        train_count: int = 0,
        val_count: int = 0,
        note: str = "",
    ):
        self.status = status
        self.sport = sport
        self.test_count = test_count
        self.metrics = metrics
        self.train_count = train_count
        self.val_count = val_count
        self.note = note

    def __repr__(self):
        return (
            f"BaselineResult(status={self.status}, sport={self.sport}, "
            f"test_count={self.test_count}, metrics={self.metrics})"
        )


def majority_class_baseline(
    y_true: List[int],
) -> Dict[str, float]:
    """Majority-class baseline: always predict the majority class.

    Returns dict of metrics where the majority class is treated as label 1.
    """
    if len(y_true) == 0:
        return {"accuracy": 0.0}

    count_class_1 = sum(1 for t in y_true if t == 1)
    count_class_0 = len(y_true) - count_class_1

    # Majority class prediction
    if count_class_1 > count_class_0:
        # Always predict 1
        y_pred = [1] * len(y_true)
        majority_is_1 = True
    elif count_class_0 > count_class_1:
        # Always predict 0
        y_pred = [0] * len(y_true)
        majority_is_1 = False
    else:
        # Tie: predict 1 randomly (deterministically: predict 1)
        y_pred = [1] * len(y_true)
        majority_is_1 = True

    metrics = compute_metrics(y_true, y_pred, task="binary")
    # Add a note about the baseline strategy
    metrics["baseline_strategy"] = (
        f"Majority-class: always predict {'1 (win)' if majority_is_1 else '0 (loss)'}"
    )
    return metrics


def prior_probability_baseline(
    y_true: List[int],
) -> Dict[str, float]:
    """Prior-probability baseline: predict win probability = P(win).

    Uses the empirical prior from y_true as the predicted probability for all
    samples, then evaluates at 0.5 threshold.
    """
    if len(y_true) == 0:
        return {"accuracy": 0.0}

    prior_win = sum(1 for t in y_true if t == 1) / len(y_true)
    # Predict the same probability for all samples
    y_pred_labels = [1 if prior_win > 0.5 else (0 if prior_win < 0.5 else (1 if i % 2 == 0 else 0)) for i in range(len(y_true))]
    y_prob = [prior_win] * len(y_true)

    metrics = compute_metrics(y_true, y_pred_labels, y_prob, task="binary")
    metrics["baseline_strategy"] = (
        f"Prior-probability: P(win)={prior_win:.4f} predicted for all samples"
    )
    return metrics


def sport_specific_baseline(
    records: List[dict],
    sport: str,
) -> Dict[str, float]:
    """Sport-specific simple statistical baseline.

    Uses sport-appropriate features to make simple predictions.
    Currently implements simple heuristics based on available data.
    """
    # This is a placeholder for sport-specific baselines that would use
    # domain knowledge (e.g., home advantage, form guides, etc.)
    # For now, fall back to majority class
    y_true = [int(round(r.get("label", 0))) for r in records if r.get("label") is not None]
    if not y_true:
        return {"accuracy": 0.0, "note": "No valid labels in records"}

    # Majority class baseline
    count_1 = sum(y_true)
    count_0 = len(y_true) - count_1
    if count_1 > count_0:
        y_pred = [1] * len(y_true)
    elif count_0 > count_1:
        y_pred = [0] * len(y_true)
    else:
        y_pred = [1] * len(y_true)  # deterministic tie-break

    metrics = compute_metrics(y_true, y_pred, task="binary")
    metrics["baseline_strategy"] = f"Sport-specific ({sport}): majority-class fallback"
    return metrics


# ---------------------------------------------------------------------------
# Dataset validation helpers
# ---------------------------------------------------------------------------

def validate_records(
    records: List[dict],
    sport: str,
) -> bool:
    """Validate that records have the expected feature schema for the given sport.

    Checks:
    - Non-empty records list
    - Each record has 'features' key
    - Each record has 'label' key
    - Feature vectors have the correct length for the sport
    """
    expected_lengths = {"basketball": 35, "cricket": 35, "volleyball": 56}

    if not records:
        print(f"  WARNING: {sport} records list is empty")
        return False

    for i, record in enumerate(records):
        if "features" not in record:
            print(f"  ERROR: Record {i} missing 'features' key")
            return False
        if "label" not in record:
            print(f"  ERROR: Record {i} missing 'label' key")
            return False

        vec_len = len(record["features"])
        expected = expected_lengths.get(sport)
        if expected is not None and vec_len != expected:
            print(
                f"  WARNING: Record {i} {sport} feature length {vec_len}, expected {expected}"
            )

    return True


def extract_labels_and_features(
    records: List[dict],
    sport: str,
) -> Tuple[List[int], List[List[float]]]:
    """Extract ground-truth labels and feature vectors from records.

    Returns
    -------
    y_true : List[int]
        Ground-truth labels.
    X : List[List[float]]
        Feature vectors.
    """
    y_true: List[int] = []
    X: List[List[float]] = []

    for record in records:
        label = record.get("label")
        if label is None:
            continue  # Skip records without labels
        try:
            y_true.append(int(round(label)))
        except (TypeError, ValueError):
            continue  # Skip records with unparseable labels

        features = record.get("features", [])
        if features is not None:
            X.append([float(f) for f in features])

    return y_true, X


# ---------------------------------------------------------------------------
# Baseline evaluation on held-out test records
# ---------------------------------------------------------------------------

def run_baseline_evaluation(
    records: List[dict],
    sport: str,
    config: Any = None,
    seed: int = 42,
) -> Dict[str, Any]:
    """Run baseline evaluation on holdout set using genuine baseline strategies.

    Implements multiple baseline strategies that use the same held-out test
    records and ground-truth labels. Removes the data_completeness-as-win
    probability rule in favor of principled baselines.

    Baselines implemented:
    1. Majority-class baseline
    2. Prior-probability baseline
    3. Sport-specific simple heuristic (where inputs available)

    All baselines use the same test set and ground-truth labels for fair comparison
    with trained models.

    **Critical: Real-data limitation — 15 records (5 per sport) = mock-provider
    generated, not production-ready. All baselines marked SOFTWARE_VERIFICATION_ONLY.
    Do NOT claim production model readiness based on these results.**

    Parameters
    ----------
    records : List[dict]
        Full dataset records with features and labels.
    sport : str
        One of "basketball", "cricket", "volleyball".
    config : Any, optional
        Sport-specific training config. If None, uses appropriate config.
    seed : int, default 42
        Random seed for reproducibility.

    Returns
    -------
    Dict[str, Any]
        Evaluation results with per-strategy metrics and shared test split.
    """
    if config is None:
        if sport == "basketball":
            config = BASKETBALL_CONFIG
        elif sport == "cricket":
            config = CRICKET_CONFIG
        elif sport == "volleyball":
            config = VOLLEYBALL_CONFIG
        else:
            config = default_config

    set_seed(seed)

    # Validate records
    if not validate_records(records, sport):
        return {
            "status": "error",
            "error": f"{sport} record validation failed — cannot evaluate",
        }

    # Split data chronologically (prevents temporal leakage)
    if sport == "cricket":
        from orchestration.dataset_prep import stratified_split_by_format

        train, val, test = stratified_split_by_format(records, 0.7, 0.2, seed)
    else:
        from orchestration.dataset_prep import chronologic_split

        train, val, test = chronologic_split(records, 0.7, 0.2, seed)

    if len(test) == 0:
        return {
            "status": "error",
            "error": f"{sport} test set is empty after split — need more historical data",
        }

    # Extract labels and features from test set
    y_true, X = extract_labels_and_features(test, sport)

    if len(y_true) == 0:
        return {
            "status": "error",
            "error": f"{sport} no valid labels found in test set — cannot evaluate",
        }

    # Strategy 1: Majority-class baseline
    majority_metrics = majority_class_baseline(y_true)

    # Strategy 2: Prior-probability baseline
    prior_metrics = prior_probability_baseline(y_true)

    # Strategy 3: Sport-specific baseline (simple heuristic)
    sport_metrics = sport_specific_baseline(test, sport)

    # Compute overall metrics summary
    all_metrics: Dict[str, float] = {}
    strategy_names: List[str] = []

    # Collect metrics across strategies, averaging where applicable
    # Accuracy
    acc_values = [
        majority_metrics.get("accuracy", 0.0),
        prior_metrics.get("accuracy", 0.0),
        sport_metrics.get("accuracy", 0.0),
    ]
    all_metrics["accuracy_mean"] = float(sum(acc_values) / len(acc_values))
    all_metrics["accuracy_std"] = float(
        math.sqrt(sum((v - all_metrics["accuracy_mean"]) ** 2 for v in acc_values) / len(acc_values))
    )
    strategy_names.append("majority_class")

    # Precision (binary average)
    prec_values = [
        majority_metrics.get("precision", 0.0),
        prior_metrics.get("precision", 0.0),
        sport_metrics.get("precision", 0.0),
    ]
    all_metrics["precision_mean"] = float(sum(prec_values) / len(prec_values))

    # Recall (binary average)
    rec_values = [
        majority_metrics.get("recall", 0.0),
        prior_metrics.get("recall", 0.0),
        sport_metrics.get("recall", 0.0),
    ]
    all_metrics["recall_mean"] = float(sum(rec_values) / len(rec_values))

    # F1 (binary average)
    f1_values = [
        majority_metrics.get("f1", 0.0),
        prior_metrics.get("f1", 0.0),
        sport_metrics.get("f1", 0.0),
    ]
    all_metrics["f1_mean"] = float(sum(f1_values) / len(f1_values))

    # ROC AUC (where available — both classes present)
    roc_auc_values = []
    for m in [majority_metrics, prior_metrics, sport_metrics]:
        auc = m.get("roc_auc")
        if auc is not None and auc != 0.5:  # 0.5 could mean only one class or random
            roc_auc_values.append(auc)
    if roc_auc_values:
        all_metrics["roc_auc_mean"] = float(sum(roc_auc_values) / len(roc_auc_values))
    else:
        # Check if any strategy has roc_auc_note
        has_note = any(
            "roc_auc_note" in m for m in [majority_metrics, prior_metrics, sport_metrics]
        )
        if has_note:
            all_metrics["roc_auc_mean"] = 0.5
            all_metrics["roc_auc_note"] = "Only one class present in test sets — ROC AUC set to 0.5"
        else:
            all_metrics["roc_auc_mean"] = 0.5
            all_metrics["roc_auc_note"] = "ROC AUC unavailable — only one class present"

    # Log loss (where probabilities available)
    log_loss_values = []
    for m in [majority_metrics, prior_metrics, sport_metrics]:
        ll = m.get("log_loss")
        if ll is not None and ll != float("inf"):
            log_loss_values.append(ll)
    if log_loss_values:
        all_metrics["log_loss_mean"] = float(sum(log_loss_values) / len(log_loss_values))
    else:
        all_metrics["log_loss_mean"] = float("inf")
        all_metrics["log_loss_note"] = "Log loss unavailable — no probability outputs"

    # Brier score
    brier_values = []
    for m in [majority_metrics, prior_metrics, sport_metrics]:
        bs = m.get("brier_score")
        if bs is not None and bs != float("inf"):
            brier_values.append(bs)
    if brier_values:
        all_metrics["brier_score_mean"] = float(sum(brier_values) / len(brier_values))
    else:
        all_metrics["brier_score_mean"] = float("inf")
        all_metrics["brier_score_note"] = "Brier score unavailable"

    # Compile per-strategy results
    per_strategy: Dict[str, Dict[str, Any]] = {
        "majority_class": majority_metrics,
        "prior_probability": prior_metrics,
        "sport_specific": sport_metrics,
    }

    # Mark all baselines with SOFTWARE_VERIFICATION_ONLY due to real-data limitation
    verification_marker = "SOFTWARE_VERIFICATION_ONLY"

    print(
        f"  {sport} baseline evaluation on {len(test)} test records "
        f"(train={len(train)}, val={len(val)}):"
    )
    print(f"    Majority-class: accuracy={majority_metrics.get('accuracy', 0):.4f}, "
          f"f1={majority_metrics.get('f1', 0):.4f}", end="")
    if "roc_auc_note" in majority_metrics:
        print(f", roc_auc={majority_metrics.get('roc_auc', 0):.4f} ({majority_metrics['roc_auc_note']})", end="")
    print()
    print(
        f"    Prior-probability: accuracy={prior_metrics.get('accuracy', 0):.4f}, "
        f"f1={prior_metrics.get('f1', 0):.4f}", end=""
    )
    if "roc_auc_note" in prior_metrics:
        print(f", roc_auc={prior_metrics.get('roc_auc', 0):.4f} ({prior_metrics['roc_auc_note']})", end="")
    print()
    print(
        f"    Sport-specific: accuracy={sport_metrics.get('accuracy', 0):.4f}, "
        f"f1={sport_metrics.get('f1', 0):.4f}", end=""
    )
    if "roc_auc_note" in sport_metrics:
        print(f", roc_auc={sport_metrics.get('roc_auc', 0):.4f} ({sport_metrics['roc_auc_note']})", end="")
    print()

    return {
        "status": "baseline_complete",
        "sport": sport,
        "test_count": len(test),
        "train_count": len(train),
        "val_count": len(val),
        "metrics_summary": all_metrics,
        "per_strategy": per_strategy,
        "test_labels": y_true,  # For potential downstream use
        "test_features": X,  # For potential downstream use
        "note": "All baselines use the same held-out test records and ground-truth labels. "
                "SOFTWARE_VERIFICATION_ONLY — 15 records (5 per sport) = mock-provider generated, "
                "not production-ready. Do NOT claim production model readiness based on these records.",
        "verification_status": verification_marker,
    }


# ---------------------------------------------------------------------------
# Validation benchmark across all three sports
# ---------------------------------------------------------------------------

def setup_validation_benchmark(
    basketball_match_ids: List[str],
    cricket_match_ids: List[str],
    volleyball_match_ids: List[str],
    seed: int = 42,
) -> Dict[str, Any]:
    """Set up validation benchmark across all three sports.

    Runs baseline evaluation for basketball, cricket, and volleyball using
    sport-appropriate splits and strategies. Each sport maintains independent
    schemas, targets, and evaluation logic.

    Parameters
    ----------
    basketball_match_ids : List[str]
        Match IDs for basketball.
    cricket_match_ids : List[str]
        Match IDs for cricket.
    volleyball_match_ids : List[str]
        Match IDs for volleyball.
    seed : int, default 42
        Random seed for reproducibility.

    Returns
    -------
    Dict[str, Any]
        Validation benchmark results across all three sports.
    """
    set_seed(seed)

    from orchestration.dataset_prep import (
        ingest_all_basketball_matches,
        ingest_all_cricket_matches,
        ingest_all_volleyball_matches,
    )

    results: Dict[str, Any] = {}

    # Basketball validation
    print(f"=== Basketball Model Validation ===")
    basketball_records = ingest_all_basketball_matches(basketball_match_ids)
    results["basketball"] = run_baseline_evaluation(basketball_records, "basketball", seed=seed)

    # Cricket validation
    print(f"=== Cricket Model Validation ===")
    cricket_records = ingest_all_cricket_matches(cricket_match_ids)
    results["cricket"] = run_baseline_evaluation(cricket_records, "cricket", seed=seed)

    # Volleyball validation
    print(f"=== Volleyball Model Validation ===")
    volleyball_records = ingest_all_volleyball_matches(volleyball_match_ids)
    results["volleyball"] = run_baseline_evaluation(volleyball_records, "volleyball", seed=seed)

    # Summary across sports
    total_test = sum(r.get("test_count", 0) for r in results.values())
    sport_accuracies = []
    sport_roc_aucs = []
    sport_roc_auc_notes: Dict[str, str] = {}
    sport_verification: Dict[str, str] = {}

    for sport, r in results.items():
        m = r.get("metrics_summary", {})
        acc = m.get("accuracy_mean", 0)
        sport_accuracies.append(acc)

        roc_auc = m.get("roc_auc_mean", 0.5)
        note = m.get("roc_auc_note", "none")
        sport_roc_aucs.append(roc_auc)
        sport_roc_auc_notes[sport] = note
        sport_verification[sport] = r.get("verification_status", "UNKNOWN")

    avg_accuracy = float(sum(sport_accuracies) / len(sport_accuracies)) if sport_accuracies else 0.0
    avg_roc_auc = float(sum(sport_roc_aucs) / len(sport_roc_aucs)) if sport_roc_aucs else 0.5

    print(f"\n=== Validation Benchmark Summary ===")
    print(f"  Total test records: {total_test}")
    print(f"  Average accuracy across sports: {avg_accuracy:.4f}")
    print(f"  Average ROC AUC across sports: {avg_roc_auc:.4f}")
    for sport, r in results.items():
        m = r.get("metrics_summary", {})
        print(
            f"  {sport}: accuracy={m.get('accuracy_mean', 0):.4f}, "
            f"roc_auc={m.get('roc_auc_mean', 0.5):.4f}, "
            f"note='{sport_roc_auc_notes.get(sport, 'none')}', "
            f"verification='{sport_verification.get(sport, 'unknown')}'"
        )

    return {
        "status": "validation_benchmark_complete",
        "sports": list(results.keys()),
        "per_sport": results,
        "summary": {
            "total_test_records": total_test,
            "average_accuracy": avg_accuracy,
            "average_roc_auc": avg_roc_auc,
        },
        "per_sport_roc_auc_notes": sport_roc_auc_notes,
        "per_sport_verification": sport_verification,
        "seed": seed,
    }