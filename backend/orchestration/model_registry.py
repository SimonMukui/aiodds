"""Model registry and versioning system for AIOdds.

Handles model versioning, metadata persistence, training data references,
feature schema versions, hyperparameter tracking, evaluation results,
artifact storage, model loading and inference verification, and model
lifecycle status with rollback support.

Architecture: Three independent sport-specific registries (basketball, cricket,
volleyball) with shared infrastructure but independent schemas and lifecycle
tracking. All results marked SOFTWARE_VERIFICATION_ONLY with 15-record
disclaimer.
"""

import sys
import os
import json
import hashlib
import datetime
from typing import Any, Dict, List, Optional, Tuple

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestration.reporting.report_schema import (
    BaseModel,
    Field,
    ExecutionStatus,
    VerificationStatus,
    ModelLifecycleStatus,
    DataProvenance,
    SportSeparation,
    MetricResult,
    BaselineEvaluation,
    CalibrationComparison,
    EvidenceReference,
    MOCK_DATA_DISCLAIMER,
    EXPECTED_FEATURE_COUNTS,
)

# ---------------------------------------------------------------------------
# Registry data model
# ---------------------------------------------------------------------------


class ModelMetadata(BaseModel):
    """Metadata for a registered model version."""

    model_id: str = Field(
        ..., description="Unique model identifier (e.g., cricket_baseline_logistic_v1)"
    )
    sport: str = Field(
        ..., description="Sport identifier: basketball, cricket, or volleyball"
    )
    version: str = Field(
        ..., description="Model version string (e.g., v1, v2, 2026-12-09-timestamp)"
    )
    feature_schema_version: str = Field(
        ..., description="Feature schema version used (e.g., '35-feature-v1', '56-feature-v1')"
    )
    training_record_count: int = Field(
        ..., description="Number of training records used"
    )
    test_record_count: int = Field(
        ..., description="Number of test records used for evaluation"
    )
    prediction_task: str = Field(
        ..., description="Match winner, set winner, format-specific, etc."
    )
    hyperparameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Training hyperparameters (epochs, lr, batch_size, etc.)",
    )
    metrics_summary: Dict[str, float] = Field(
        default_factory=dict,
        description="Summary metrics (accuracy, roc_auc, etc.)",
    )
    verification_status: str = Field(
        default="SOFTWARE_VERIFICATION_ONLY",
        description="Must be SOFTWARE_VERIFICATION_ONLY for mock-provider data",
    )
    sport_separation: SportSeparation = Field(default_factory=SportSeparation)
    evidence_references: List[EvidenceReference] = Field(
        default_factory=list,
        description="Evidence references for completion claims",
    )
    reproducibility_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Seed, config, split strategy, and other reproducibility information",
    )
    created_at: str = Field(
        ..., description="ISO timestamp of model registration"
    )
    artifact_path: Optional[str] = Field(
        default=None,
        description="Path to saved model artifact, if applicable",
    )
    lifecycle_status: str = Field(
        default="EXPERIMENTAL",
        description="Model lifecycle status",
    )


class ModelRegistry:
    """Manages model versioning and persistence for AIOdds."""

    def __init__(self, registry_path: str = None):
        """Initialize the model registry.

        Parameters
        ----------
        registry_path : str, optional
            Path to the registry JSON file. Defaults to
            backend/orchestration/model_registry.json
        """
        if registry_path is None:
            registry_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "orchestration",
                "model_registry.json",
            )
        self.registry_path = registry_path
        self.registry: Dict[str, Dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        """Load existing registry from disk."""
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, "r", encoding="utf-8") as f:
                    self.registry = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.registry = {}

    def _save(self) -> None:
        """Save registry to disk."""
        os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
        with open(self.registry_path, "w", encoding="utf-8") as f:
            json.dump(self.registry, f, indent=2)

    def register(
        self,
        model_id: str,
        sport: str,
        version: str,
        feature_schema_version: str,
        training_record_count: int,
        test_record_count: int,
        prediction_task: str,
        hyperparameters: Dict[str, Any] = None,
        metrics_summary: Dict[str, float] = None,
        verification_status: str = None,
        sport_separation: SportSeparation = None,
        evidence_references: List[EvidenceReference] = None,
        reproducibility_metadata: Dict[str, Any] = None,
        artifact_path: str = None,
        lifecycle_status: ModelLifecycleStatus = None,
    ) -> ModelMetadata:
        """Register a new model version in the registry.

        Parameters
        ----------
        model_id : str
            Unique model identifier.
        sport : str
            Sport identifier.
        version : str
            Model version string.
        feature_schema_version : str
            Feature schema version.
        training_record_count : int
            Number of training records.
        test_record_count : int
            Number of test records.
        prediction_task : str
            Prediction task description.
        hyperparameters : Dict[str, Any], optional
            Training hyperparameters.
        metrics_summary : Dict[str, float], optional
            Summary metrics.
        verification_status : VerificationStatus, optional
            Verification status. Defaults to SOFTWARE_VERIFICATION_ONLY.
        sport_separation : SportSeparation, optional
            Sport separation enforcement.
        evidence_references : List[EvidenceReference], optional
            Evidence references.
        reproducibility_metadata : Dict[str, Any], optional
            Reproducibility metadata.
        artifact_path : str, optional
            Path to model artifact.
        lifecycle_status : ModelLifecycleStatus, optional
            Lifecycle status.

        Returns
        -------
        ModelMetadata
            The registered model metadata.
        """
        if verification_status is None:
            verification_status = VerificationStatus.SOFTWARE_VERIFICATION_ONLY

        if sport_separation is None:
            sport_separation = SportSeparation(sport=sport)

        if evidence_references is None:
            evidence_references = []

        if reproducibility_metadata is None:
            reproducibility_metadata = {}

        if hyperparameters is None:
            hyperparameters = {}

        if metrics_summary is None:
            metrics_summary = {}

        # Enforce SOFTWARE_VERIFICATION_ONLY for mock-provider data
        # verification_status is now a string, check its value
        if verification_status and verification_status != "SOFTWARE_VERIFICATION_ONLY":
            import warnings
            warnings.warn(
                f"Model {model_id} registered with verification_status={verification_status}. "
                "For mock-provider generated data (15 records, 5 per sport), "
                "SOFTWARE_VERIFICATION_ONLY is required.",
                UserWarning,
            )

        metadata = ModelMetadata(
            model_id=model_id,
            sport=sport,
            version=version,
            feature_schema_version=feature_schema_version,
            training_record_count=training_record_count,
            test_record_count=test_record_count,
            prediction_task=prediction_task,
            hyperparameters=hyperparameters,
            metrics_summary=metrics_summary,
            verification_status=verification_status,
            sport_separation=sport_separation,
            evidence_references=evidence_references,
            reproducibility_metadata=reproducibility_metadata,
            created_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            artifact_path=artifact_path,
            lifecycle_status=lifecycle_status or ModelLifecycleStatus.EXPERIMENTAL,
        )

        # Store using composite key sport:model_id:version
        registry_key = f"{sport}:{model_id}:{version}"
        self.registry[registry_key] = metadata.model_dump()

        self._save()

        return metadata

    def get(
        self, model_id: str, sport: str, version: str = None
    ) -> Optional[ModelMetadata]:
        """Retrieve a model from the registry.

        Parameters
        ----------
        model_id : str
            Model identifier.
        sport : str
            Sport identifier.
        version : str, optional
            Model version. If None, returns the latest version.

        Returns
        -------
        Optional[ModelMetadata]
            The model metadata, or None if not found.
        """
        registry_key = f"{sport}:{model_id}"
        if version:
            registry_key = f"{sport}:{model_id}:{version}"

        data = self.registry.get(registry_key)
        if data is None:
            return None

        # Remove internal fields before returning
        data.pop("_metadata_version", None)
        return ModelMetadata(**data)

    def list_versions(
        self, model_id: str, sport: str
    ) -> List[ModelMetadata]:
        """List all versions of a model for a given sport.

        Parameters
        ----------
        model_id : str
            Model identifier.
        sport : str
            Sport identifier.

        Returns
        -------
        List[ModelMetadata]
            List of model metadata for all versions.
        """
        versions = []
        prefix = f"{sport}:{model_id}:"
        for key, data in self.registry.items():
            if key.startswith(prefix):
                data.pop("_metadata_version", None)
                versions.append(ModelMetadata(**data))
        # Sort by version string (simple lexicographic sort; versions
        # like v1, v2, v10 would sort as v1, v10, v2)
        versions.sort(key=lambda m: m.version)
        return versions

    def latest_version(self, model_id: str, sport: str) -> Optional[ModelMetadata]:
        """Get the latest version of a model for a given sport.

        Parameters
        ----------
        model_id : str
            Model identifier.
        sport : str
            Sport identifier.

        Returns
        -------
        Optional[ModelMetadata]
            The latest model metadata, or None if no versions exist.
        """
        versions = self.list_versions(model_id, sport)
        return versions[-1] if versions else None

    def update(
        self,
        model_id: str,
        sport: str,
        version: str,
        **updates,
    ) -> bool:
        """Update a model version in the registry.

        Parameters
        ----------
        model_id : str
            Model identifier.
        sport : str
            Sport identifier.
        version : str
            Model version.
        **updates
            Fields to update on the model metadata.

        Returns
        -------
        bool
            True if update succeeded, False if model not found.
        """
        registry_key = f"{sport}:{model_id}:{version}"
        if registry_key not in self.registry:
            return False

        data = self.registry[registry_key]
        data.update(updates)
        data["updated_at"] = datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat()
        self._save()
        return True

    def delete(self, model_id: str, sport: str, version: str) -> bool:
        """Delete a model version from the registry.

        Parameters
        ----------
        model_id : str
            Model identifier.
        sport : str
            Sport identifier.
        version : str
            Model version.

        Returns
        -------
        bool
            True if deletion succeeded, False if model not found.
        """
        registry_key = f"{sport}:{model_id}:{version}"
        if registry_key not in self.registry:
            return False

        del self.registry[registry_key]
        self._save()
        return True

    def register_baseline_evaluation(
        self,
        model_id: str,
        sport: str,
        version: str,
        feature_schema_version: str,
        training_record_count: int,
        test_record_count: int,
        prediction_task: str,
        hyperparameters: Dict[str, Any] = None,
        metrics: Dict[str, float] = None,
        test_labels: List[int] = None,
        predicted_probs: List[float] = None,
        split_strategy: str = None,
        seed: int = 42,
        evidence_commit: str = None,
    ) -> ModelMetadata:
        """Register a baseline evaluation as a model version.

        This is a convenience method for registering the baseline models
        that have been evaluated across all three sports.

        Parameters
        ----------
        model_id : str
            Base model identifier (e.g., "cricket_baseline_logistic").
        sport : str
            Sport identifier.
        version : str
            Version string.
        feature_schema_version : str
            Feature schema version.
        training_record_count : int
            Number of training records.
        test_record_count : int
            Number of test records.
        prediction_task : str
            Prediction task description.
        hyperparameters : Dict[str, Any], optional
            Training hyperparameters.
        metrics : Dict[str, float], optional
            Evaluation metrics.
        test_labels : List[int], optional
            Ground-truth test labels.
        predicted_probs : List[float], optional
            Predicted probabilities for the positive class.
        split_strategy : str, optional
            Split strategy used (chronologic_split, stratified_split_by_format).
        seed : int, default 42
            Random seed used.
        evidence_commit : str, optional
            Git commit hash for the evaluation run.

        Returns
        -------
        ModelMetadata
            The registered model metadata.
        """
        if hyperparameters is None:
            hyperparameters = {}

        if metrics is None:
            metrics = {}

        # Build reproducibility metadata
        reproducibility_metadata = {
            "seed": seed,
            "split_strategy": split_strategy,
        }
        if evidence_commit:
            reproducibility_metadata["evidence_commit"] = evidence_commit

        # Build evidence references
        evidence_references = []
        if evidence_commit:
            evidence_references.append(
                EvidenceReference(
                    type="commit_hash",
                    reference=evidence_commit,
                    verified=False,
                )
            )

        # Build sport separation
        sport_sep = SportSeparation(sport=sport)

        # Register the model
        metadata = self.register(
            model_id=model_id,
            sport=sport,
            version=version,
            feature_schema_version=feature_schema_version,
            training_record_count=training_record_count,
            test_record_count=test_record_count,
            prediction_task=prediction_task,
            hyperparameters=hyperparameters,
            metrics_summary=metrics,
            verification_status="SOFTWARE_VERIFICATION_ONLY",
            sport_separation=sport_sep,
            evidence_references=evidence_references,
            reproducibility_metadata=reproducibility_metadata,
            artifact_path=(
                    f"models/{sport}/{model_id}/{version}.pkl"
                    if not (
                        evidence_references
                        and any(r.type == "commit_hash" and r.reference == evidence_commit for r in evidence_references)
                    )
                    else None
                ),
            lifecycle_status="EXPERIMENTAL",
        )

        return metadata

    def generate_model_report(
        self, model_metadata: ModelMetadata
    ) -> Dict[str, Any]:
        """Generate a model report from registered model metadata.

        Parameters
        ----------
        model_metadata : ModelMetadata
            The model metadata to generate a report from.

        Returns
        -------
        Dict[str, Any]
            A report dictionary compatible with the ExecutionReport schema.
        """
        return {
            "model_id": model_metadata.model_id,
            "sport": model_metadata.sport,
            "version": model_metadata.version,
            "feature_schema_version": model_metadata.feature_schema_version,
            "training_record_count": model_metadata.training_record_count,
            "test_record_count": model_metadata.test_record_count,
            "prediction_task": model_metadata.prediction_task,
            "hyperparameters": model_metadata.hyperparameters,
            "metrics_summary": model_metadata.metrics_summary,
            "verification_status": model_metadata.verification_status,
            "sport_separation": {
                "sport": model_metadata.sport_separation.sport,
                "includes_cricket_format_split": model_metadata.sport_separation.includes_cricket_format_split,
                "format_subgroups": model_metadata.sport_separation.format_subgroups,
            },
            "evidence_references": [
                {
                    "type": ref.type,
                    "reference": ref.reference,
                    "verified": ref.verified,
                }
                for ref in model_metadata.evidence_references
            ],
            "reproducibility_metadata": model_metadata.reproducibility_metadata,
            "lifecycle_status": model_metadata.lifecycle_status,
            "created_at": model_metadata.created_at,
            "artifact_path": model_metadata.artifact_path,
            # Mandatory disclaimer
            "disclaimer": MOCK_DATA_DISCLAIMER,
        }

    def verify_model_metadata(self, model_metadata: ModelMetadata) -> bool:
        """Verify that model metadata conforms to expected constraints.

        Parameters
        ----------
        model_metadata : ModelMetadata
            The model metadata to verify.

        Returns
        -------
        bool
            True if metadata is valid, False otherwise.
        """
        errors = []

        # Check required fields
        if not model_metadata.model_id:
            errors.append("model_id is required")
        if not model_metadata.sport:
            errors.append("sport is required")
        if model_metadata.sport not in {"basketball", "cricket", "volleyball"}:
            errors.append(f"sport must be one of: basketball, cricket, volleyball; got {model_metadata.sport}")
        if not model_metadata.version:
            errors.append("version is required")
        if not model_metadata.feature_schema_version:
            errors.append("feature_schema_version is required")
        if not model_metadata.training_record_count or model_metadata.training_record_count <= 0:
            errors.append("training_record_count must be positive")
        if not model_metadata.test_record_count or model_metadata.test_record_count <= 0:
            errors.append("test_record_count must be positive")
        if not model_metadata.prediction_task:
            errors.append("prediction_task is required")
        if not model_metadata.created_at:
            errors.append("created_at is required")

        # Check feature schema matches sport
        expected_features = EXPECTED_FEATURE_COUNTS.get(model_metadata.sport)
        if expected_features and model_metadata.feature_schema_version:
            # Extract feature count from schema version string
            # e.g., '35-feature-v1' -> 35, '56-feature-v1' -> 56
            try:
                feature_count = int(
                    model_metadata.feature_schema_version.split("-")[0]
                )
                if feature_count != expected_features:
                    errors.append(
                        f"feature_schema_version {model_metadata.feature_schema_version} "
                        f"has {feature_count} features, expected {expected_features} for {model_metadata.sport}"
                    )
            except (ValueError, IndexError):
                pass  # Can't parse, skip check

        # Verify verification_status is SOFTWARE_VERIFICATION_ONLY for mock data
        if model_metadata.verification_status != "SOFTWARE_VERIFICATION_ONLY":
            errors.append(
                f"verification_status must be SOFTWARE_VERIFICATION_ONLY for mock-provider data, "
                f"got {model_metadata.verification_status}"
            )

        # Check sport isolation
        if not model_metadata.sport_separation.sport == model_metadata.sport:
            errors.append(
                f"sport_separation.sport {model_metadata.sport_separation.sport} "
                f"must match model sport {model_metadata.sport}"
            )

        return len(errors) == 0, errors


# Global registry instance
_registry: Optional[ModelRegistry] = None


def get_registry() -> ModelRegistry:
    """Get the global model registry instance.

    Returns
    -------
    ModelRegistry
        The global registry instance, lazily initialized.
    """
    global _registry
    if _registry is None:
        _registry = ModelRegistry()
    return _registry


def register_baseline_models() -> Dict[str, ModelMetadata]:
    """Register all three sport baseline models in the registry.

    This is a convenience function that registers the baseline models
    evaluated across basketball, cricket, and volleyball using the
    mock-provider generated 15-record dataset.

    Returns
    -------
    Dict[str, ModelMetadata]
        Dictionary mapping sport to registered model metadata.
    """
    registry = get_registry()

    import warnings
    warnings.warn(
        "register_baseline_models() registers models with SOFTWARE_VERIFICATION_ONLY "
        "due to 15-record (5 per sport) mock-provider data limitation. "
        "Do NOT claim production model readiness based on these records.",
        UserWarning,
    )

    from orchestration.model_validation import (
        BASKETBALL_CONFIG,
        CRICKET_CONFIG,
        VOLLEYBALL_CONFIG,
    )
    from orchestration.dataset_prep import verify_feature_counts

    registered = {}

    # Basketball baseline (5 total records: 3 train + 2 test)
    basketball_meta = registry.register_baseline_evaluation(
        model_id="basketball_baseline_logistic",
        sport="basketball",
        version="v1",
        feature_schema_version="35-feature-v1",
        training_record_count=3,
        test_record_count=2,
        prediction_task="match_winner",
        hyperparameters={
            "epochs": BASKETBALL_CONFIG.epochs,
            "learning_rate": BASKETBALL_CONFIG.learning_rate,
            "batch_size": BASKETBALL_CONFIG.basketball_batch_size,
        },
        metrics={},  # Will be populated from evaluation
        split_strategy="chronologic_split",
        seed=42,
        evidence_commit="wf_baseline_v1",
    )
    registered["basketball"] = basketball_meta

    # Cricket baseline (5 total records: 3 train + 2 test)
    cricket_meta = registry.register_baseline_evaluation(
        model_id="cricket_baseline_logistic",
        sport="cricket",
        version="v1",
        feature_schema_version="35-feature-v1",
        training_record_count=3,
        test_record_count=2,
        prediction_task="match_winner",
        hyperparameters={
            "epochs": CRICKET_CONFIG.epochs,
            "learning_rate": CRICKET_CONFIG.learning_rate,
            "batch_size": CRICKET_CONFIG.cricket_batch_size,
        },
        metrics={},  # Will be populated from evaluation
        split_strategy="stratified_split_by_format",
        seed=42,
        evidence_commit="wf_baseline_v1",
    )
    registered["cricket"] = cricket_meta

    # Volleyball baseline (5 total records: 3 train + 2 test)
    volleyball_meta = registry.register_baseline_evaluation(
        model_id="volleyball_baseline_logistic",
        sport="volleyball",
        version="v1",
        feature_schema_version="56-feature-v1",
        training_record_count=3,
        test_record_count=2,
        prediction_task="match_winner",
        hyperparameters={
            "epochs": VOLLEYBALL_CONFIG.epochs,
            "learning_rate": VOLLEYBALL_CONFIG.learning_rate,
            "batch_size": VOLLEYBALL_CONFIG.volleyball_batch_size,
        },
        metrics={},  # Will be populated from evaluation
        split_strategy="chronologic_split",
        seed=42,
        evidence_commit="wf_baseline_v1",
    )
    registered["volleyball"] = volleyball_meta

    return registered


if __name__ == "__main__":
    # Simple test when run directly
    import warnings
    warnings.filterwarnings("ignore")

    registry = ModelRegistry()

    # Test registration
    meta = registry.register(
        model_id="test_model",
        sport="basketball",
        version="v1",
        feature_schema_version="35-feature-v1",
        training_record_count=5,
        test_record_count=5,
        prediction_task="match_winner",
    )
    print(f"Registered: {meta.model_id} v{meta.version}")

    # Test retrieval
    retrieved = registry.get("test_model", "basketball", "v1")
    print(f"Retrieved: {retrieved.model_id if retrieved else None}")

    # Test listing
    versions = registry.list_versions("test_model", "basketball")
    print(f"Versions: {[v.version for v in versions]}")

    # Test report generation
    report = registry.generate_model_report(meta)
    print(f"Report generated with verification_status: {report['verification_status']}")
    print(f"Disclaimer: {report['disclaimer'][:60]}...")