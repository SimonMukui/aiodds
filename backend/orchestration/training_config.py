"""Shared training configuration for AIOdds model training pipelines.

Centralizes hyperparameters, batch sizes, epoch settings, and validation
strategies used across basketball, cricket, and volleyball training pipelines.
"""

import random
from dataclasses import dataclass
from typing import Literal


def set_seed(seed: int = 42) -> None:
    """Set random seed for reproducibility across Python random, numpy, and other libraries."""
    random.seed(seed)


@dataclass
class TrainingConfig:
    """Shared training hyperparameters and configuration."""

    # Model architecture
    model_version: str = "1.0.0"
    input_dropout: float = 0.1
    hidden_dropout: float = 0.2

    # Training epochs
    epochs: int = 100
    early_stopping_patience: int = 10
    learning_rate: float = 1e-3

    # Batch sizes per sport
    basketball_batch_size: int = 32
    cricket_batch_size: int = 32
    soccer_batch_size: int = 32
    volleyball_batch_size: int = 32
    baseball_batch_size: int = 32

    # Validation strategy
    validation_split: float = 0.2
    test_split: float = 0.1
    chronological_split: bool = True  # Prevent temporal leakage
    stratify_by_format: bool = True  # For cricket T20/ODI/Test coverage

    # Device/precision
    device: Literal["cpu", "cuda"] = "cpu"
    precision: Literal["float32", "float16", "bfloat16"] = "float32"

    # Random seed for reproducibility
    random_seed: int = 42

    # Model checkpointing
    checkpoint_dir: str = "./data/models/checkpoints"
    max_checkpoints_to_keep: int = 5
    save_best_only: bool = True

    # Logging
    log_interval: int = 10  # batches between loss logs
    metric_interval: int = 50  # batches between metric logs


@dataclass
class ExperimentConfig:
    """Experiment tracking configuration."""

    project_name: str = "ai-odds"
    experiment_id: str = None  # Auto-generated
    run_name: str = None  # Auto-generated or custom

    # Tracking enabled
    track_losses: bool = True
    track_metrics: bool = True
    track_parameters: bool = True

    # Artifact persistence
    save_model_artifacts: bool = True
    save_feature_importance: bool = False
    upload_artifacts: bool = False


# Default shared config instance
default_config = TrainingConfig()

# Sport-specific overrides
BASKETBALL_CONFIG = TrainingConfig(
    epochs=200,  # Basketball may need more epochs
    learning_rate=5e-4,
    basketball_batch_size=32,
)

CRICKET_CONFIG = TrainingConfig(
    epochs=200,  # Cricket with format stratification
    learning_rate=5e-4,
    cricket_batch_size=32,
    stratify_by_format=True,  # Ensure T20/ODI/Test coverage
)

VOLLEYBALL_CONFIG = TrainingConfig(
    epochs=150,  # Volleyball with 56 features
    learning_rate=5e-4,
    volleyball_batch_size=32,
)

SOCCER_CONFIG = TrainingConfig(
    epochs=200,  # Soccer with 35 features
    learning_rate=5e-4,
    soccer_batch_size=32,
)

BASEBALL_CONFIG = TrainingConfig(
    epochs=200,  # Baseball with 51 features
    learning_rate=5e-4,
    baseball_batch_size=32,
)
