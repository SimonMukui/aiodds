"""Model training pipeline setup for AIOdds.

Sets up training infrastructure for basketball, cricket, and volleyball
models with proper feature vector handling, validation strategies, and
experiment tracking integration.

This module is called during Stage 5.2 to configure reproducible training
setups with baseline models for each sport.
"""

import random
from typing import Any

import numpy as np

from orchestration.dataset_prep import (
    chronologic_split,
    ingest_all_baseball_matches,
    ingest_all_basketball_matches,
    ingest_all_cricket_matches,
    ingest_all_soccer_matches,
    ingest_all_volleyball_matches,
    stratified_split_by_format,
    verify_feature_counts,
)
from orchestration.training_config import (
    BASEBALL_CONFIG,
    BASKETBALL_CONFIG,
    CRICKET_CONFIG,
    SOCCER_CONFIG,
    VOLLEYBALL_CONFIG,
)


def set_seed(seed: int = None) -> None:
    """Set random seeds for reproducibility."""
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)  # noqa: NPY002 - used for backward compatibility in legacy code


def validate_feature_counts(records: list[dict]) -> bool:
    """Verify that all records have correct feature vector lengths."""
    verify = verify_feature_counts(records)
    discrepancies = verify["discrepancies"]
    return not discrepancies


def basketball_training_pipeline(
    match_ids: list[str],
    config: Any = None,
    seed: int = 42,
) -> dict[str, Any]:
    """Set up basketball training pipeline.

    Ingests basketball match data, verifies feature counts,
    and prepares train/val/test splits.

    Args:
        match_ids: List of basketball match IDs to ingest
        config: TrainingConfig instance (uses default if None)
        seed: Random seed for reproducibility

    Returns:
        Dict with pipeline setup results including splits
    """
    if config is None:
        config = BASKETBALL_CONFIG

    set_seed(seed)

    # Ingest basketball matches
    records = ingest_all_basketball_matches(match_ids)

    if not records:
        return {"status": "no_data", "error": "No basketball records ingested"}

    # Verify feature counts
    if not validate_feature_counts(records):
        return {"status": "feature_count_error", "error": "Basketball feature count mismatch"}

    # Chronological split (basketball doesn't have formats to stratify)
    train, val, test = chronologic_split(records,
                                        train_ratio=0.7,
                                        val_ratio=0.2,
                                        seed=seed)


    return {
        "status": "configured",
        "sport": "basketball",
        "total_records": len(records),
        "train_count": len(train),
        "val_count": len(val),
        "test_count": len(test),
        "config": {
            "epochs": config.epochs,
            "learning_rate": config.learning_rate,
            "batch_size": config.basketball_batch_size,
        },
        "seed": seed,
    }


def cricket_training_pipeline(
    match_ids: list[str],
    config: Any = None,
    seed: int = 42,
) -> dict[str, Any]:
    """Set up cricket training pipeline.

    Ingests cricket match data with format stratification,
    and prepares train/val/test splits ensuring T20/ODI/Test coverage.

    Args:
        match_ids: List of cricket match IDs to ingest
        config: TrainingConfig instance (uses default if None)
        seed: Random seed for reproducibility

    Returns:
        Dict with pipeline setup results including stratified splits
    """
    if config is None:
        config = CRICKET_CONFIG

    set_seed(seed)

    # Ingest cricket matches
    records = ingest_all_cricket_matches(match_ids)

    if not records:
        return {"status": "no_data", "error": "No cricket records ingested"}

    # Verify feature counts
    if not validate_feature_counts(records):
        return {"status": "feature_count_error", "error": "Cricket feature count mismatch"}

    # Stratified split by format to ensure T20/ODI/Test coverage
    train, val, test = stratified_split_by_format(records,
                                                 train_ratio=0.7,
                                                 val_ratio=0.2,
                                                 seed=seed)

    # Count formats in each split
    train_formats = {}
    val_formats = {}
    test_formats = {}

    for r in train:
        fmt = r["metadata"].get("format_type", "T20")
        train_formats[fmt] = train_formats.get(fmt, 0) + 1
    for r in val:
        fmt = r["metadata"].get("format_type", "T20")
        val_formats[fmt] = val_formats.get(fmt, 0) + 1
    for r in test:
        fmt = r["metadata"].get("format_type", "T20")
        test_formats[fmt] = test_formats.get(fmt, 0) + 1


    return {
        "status": "configured",
        "sport": "cricket",
        "total_records": len(records),
        "train_count": len(train),
        "val_count": len(val),
        "test_count": len(test),
        "format_splits": {
            "train": train_formats,
            "val": val_formats,
            "test": test_formats,
        },
        "config": {
            "epochs": config.epochs,
            "learning_rate": config.learning_rate,
            "batch_size": config.cricket_batch_size,
        },
        "seed": seed,
    }


def volleyball_training_pipeline(
    match_ids: list[str],
    config: Any = None,
    seed: int = 42,
) -> dict[str, Any]:
    """Set up volleyball training pipeline.

    Ingests volleyball match data and prepares train/val/test splits.

    Args:
        match_ids: List of volleyball match IDs to ingest
        config: TrainingConfig instance (uses default if None)
        seed: Random seed for reproducibility

    Returns:
        Dict with pipeline setup results including splits
    """
    if config is None:
        config = VOLLEYBALL_CONFIG

    set_seed(seed)

    # Ingest volleyball matches
    records = ingest_all_volleyball_matches(match_ids)

    if not records:
        return {"status": "no_data", "error": "No volleyball records ingested"}

    # Verify feature counts
    if not validate_feature_counts(records):
        return {"status": "feature_count_error", "error": "Volleyball feature count mismatch"}

    # Chronological split (volleyball doesn't have formats to stratify)
    train, val, test = chronologic_split(records,
                                        train_ratio=0.7,
                                        val_ratio=0.2,
                                        seed=seed)


    return {
        "status": "configured",
        "sport": "volleyball",
        "total_records": len(records),
        "train_count": len(train),
        "val_count": len(val),
        "test_count": len(test),
        "config": {
            "epochs": config.epochs,
            "learning_rate": config.learning_rate,
            "batch_size": config.volleyball_batch_size,
        },
        "seed": seed,
    }


def soccer_training_pipeline(
    match_ids: list[str],
    config: Any = None,
    seed: int = 42,
) -> dict[str, Any]:
    """Set up soccer training pipeline.

    Ingests soccer match data and prepares train/val/test splits.

    Args:
        match_ids: List of soccer match IDs to ingest
        config: TrainingConfig instance (uses default if None)
        seed: Random seed for reproducibility

    Returns:
        Dict with pipeline setup results including splits
    """
    if config is None:
        config = SOCCER_CONFIG

    set_seed(seed)

    # Ingest soccer matches
    records = ingest_all_soccer_matches(match_ids)

    if not records:
        return {"status": "no_data", "error": "No soccer records ingested"}

    # Verify feature counts
    if not validate_feature_counts(records):
        return {"status": "feature_count_error", "error": "Soccer feature count mismatch"}

    # Chronological split (soccer doesn't have formats to stratify)
    train, val, test = chronologic_split(records,
                                        train_ratio=0.7,
                                        val_ratio=0.2,
                                        seed=seed)


    return {
        "status": "configured",
        "sport": "soccer",
        "total_records": len(records),
        "train_count": len(train),
        "val_count": len(val),
        "test_count": len(test),
        "config": {
            "epochs": config.epochs,
            "learning_rate": config.learning_rate,
            "batch_size": config.soccer_batch_size,
        },
        "seed": seed,
    }


def baseball_training_pipeline(
    match_ids: list[str],
    config: Any = None,
    seed: int = 42,
) -> dict[str, Any]:
    """Set up baseball training pipeline.

    Ingests baseball match data and prepares train/val/test splits.

    Args:
        match_ids: List of baseball match IDs to ingest
        config: TrainingConfig instance (uses default if None)
        seed: Random seed for reproducibility

    Returns:
        Dict with pipeline setup results including splits
    """
    if config is None:
        config = BASEBALL_CONFIG

    set_seed(seed)

    # Ingest baseball matches
    records = ingest_all_baseball_matches(match_ids)

    if not records:
        return {"status": "no_data", "error": "No baseball records ingested"}

    # Verify feature counts
    if not validate_feature_counts(records):
        return {"status": "feature_count_error", "error": "Baseball feature count mismatch"}

    # Chronological split (baseball doesn't have formats to stratify)
    train, val, test = chronologic_split(records,
                                        train_ratio=0.7,
                                        val_ratio=0.2,
                                        seed=seed)


    return {
        "status": "configured",
        "sport": "baseball",
        "total_records": len(records),
        "train_count": len(train),
        "val_count": len(val),
        "test_count": len(test),
        "config": {
            "epochs": config.epochs,
            "learning_rate": config.learning_rate,
            "batch_size": config.baseball_batch_size,
        },
        "seed": seed,
    }


def setup_all_training_pipelines(
    basketball_ids: list[str],
    cricket_ids: list[str],
    volleyball_ids: list[str],
    soccer_ids: list[str],
    baseball_ids: list[str],
    seed: int = 42,
) -> dict[str, Any]:
    """Set up training pipelines for all five sports."""

    set_seed(seed)

    results = {}

    # Basketball pipeline
    results["basketball"] = basketball_training_pipeline(basketball_ids, seed=seed)

    # Cricket pipeline
    results["cricket"] = cricket_training_pipeline(cricket_ids, seed=seed)

    # Volleyball pipeline
    results["volleyball"] = volleyball_training_pipeline(volleyball_ids, seed=seed)

    # Soccer pipeline
    results["soccer"] = soccer_training_pipeline(soccer_ids, seed=seed)

    # Baseball pipeline
    results["baseball"] = baseball_training_pipeline(baseball_ids, seed=seed)

    # Summary
    total_records = sum(r.get("total_records", 0) for r in results.values())
    total_train = sum(r.get("train_count", 0) for r in results.values())
    total_val = sum(r.get("val_count", 0) for r in results.values())
    total_test = sum(r.get("test_count", 0) for r in results.values())


    # Verify all feature counts across sports
    # We can't easily combine here without actual match data, but the individual
    # pipeline calls already verified counts

    return {
        "status": "all_configured",
        "sports": list(results.keys()),
        "per_sport": results,
        "summary": {
            "total_records": total_records,
            "total_train": total_train,
            "total_val": total_val,
            "total_test": total_test,
        },
        "seed": seed,
    }
