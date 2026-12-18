#!/usr/bin/env python3
"""Model artifact extraction script for AIOdds deployment pipeline.

This script scans for model artifacts in backend/app/sports, reads modelspec.json
for metadata, generates SHA256 checksums, and updates orchestration/model_registry.json.

Path convention:
  models/{sport}/{model_id}/v1.pkl → models/basketball/basketball_baseline_logistic/v1.pkl

Usage:
    python orchestration/extract_model_artifacts.py
"""

import os
import sys
import json
import hashlib
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Base paths - handle both script execution and exec() contexts
if '__file__' in dir():
    PROJECT_ROOT = Path(__file__).parent.parent
else:
    # When executed via exec(), use current working directory
    PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'orchestration' else Path.cwd() / '..'
PROJECT_ROOT = PROJECT_ROOT.resolve()
SPORTS_DIR = PROJECT_ROOT / "app" / "sports"
MODEL_ARCHIVES_DIR = PROJECT_ROOT / "orchestration"
REGISTRY_PATH = MODEL_ARCHIVES_DIR / "model_registry.json"


def compute_sha256(file_path: Path) -> str:
    """Compute SHA256 checksum of a file.

    Parameters
    ----------
    file_path : Path
        Path to the file to checksum.

    Returns
    -------
    str
        Hexadecimal SHA256 checksum string.
    """
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def find_model_artifacts(sports_dir: Path) -> Dict[str, List[Path]]:
    """Scan for model artifacts in sports directories.

    Looks for models/*/*/v1.pkl convention under each sport directory.

    Parameters
    ----------
    sports_dir : Path
        Root sports directory to scan.

    Returns
    -------
    Dict[str, List[Path]]
        Dictionary mapping sport name to list of model artifact paths.
    """
    artifacts: Dict[str, List[Path]] = {}

    if not sports_dir.exists():
        logger.warning(f"Sports directory does not exist: {sports_dir}")
        return artifacts

    for sport_dir in sports_dir.iterdir():
        if not sport_dir.is_dir():
            continue

        sport_name = sport_dir.name
        sport_artifacts: List[Path] = []

        # Look for models/{sport}/*/*/v1.pkl structure
        models_dir = sport_dir / "models"
        if models_dir.exists() and models_dir.is_dir():
            for model_id_dir in models_dir.iterdir():
                if not model_id_dir.is_dir():
                    continue

                model_id = model_id_dir.name
                v1_pkl = model_id_dir / "v1.pkl"
                if v1_pkl.exists() and v1_pkl.is_file():
                    sport_artifacts.append(v1_pkl)
                    logger.info(f"Found model artifact: {v1_pkl}")

        artifacts[sport_name] = sport_artifacts

    return artifacts


def read_modelspec(model_dir: Path) -> Optional[Dict[str, Any]]:
    """Read modelspec.json from a model directory.

    Parameters
    ----------
    model_dir : Path
        Path to the model directory containing modelspec.json.

    Returns
    -------
    Optional[Dict[str, Any]]
        Model specification dictionary, or None if not found.
    """
    modelspec_path = model_dir / "modelspec.json"
    if not modelspec_path.exists():
        logger.warning(f"modelspec.json not found: {modelspec_path}")
        return None

    try:
        with open(modelspec_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse modelspec.json: {modelspec_path}: {e}")
        return None


def extract_model_id_from_path(artifact_path: Path) -> Optional[str]:
    """Extract model_id from a model artifact path.

    Expected path format: .../sports/{sport}/models/{model_id}/v1.pkl

    Parameters
    ----------
    artifact_path : Path
        Path to the model artifact.

    Returns
    -------
    Optional[str]
        Model ID string, or None if path format doesn't match.
    """
    parts = artifact_path.parts

    # Find the models directory in the path and get the next component
    try:
        models_idx = parts.index("models")
        if models_idx + 1 < len(parts) - 1:
            return parts[models_idx + 1]
    except ValueError:
        pass

    return None


def load_registry() -> Dict[str, Any]:
    """Load the existing model registry.

    Returns
    -------
    Dict[str, Any]
        Registry contents, empty dict if not found or invalid.
    """
    if not REGISTRY_PATH.exists():
        logger.info(f"Registry file does not exist, creating new: {REGISTRY_PATH}")
        return {}

    try:
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse registry file: {REGISTRY_PATH}: {e}")
        return {}


def save_registry(registry: Dict[str, Any]) -> bool:
    """Save the updated model registry.

    Parameters
    ----------
    registry : Dict[str, Any]
        Registry contents to save.

    Returns
    -------
    bool
        True if save succeeded, False otherwise.
    """
    try:
        os.makedirs(REGISTRY_PATH.parent, exist_ok=True)
        with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
            json.dump(registry, f, indent=2)
        logger.info(f"Saved registry to {REGISTRY_PATH}")
        return True
    except IOError as e:
        logger.error(f"Failed to save registry: {e}")
        return False


def update_registry(
    registry: Dict[str, Any],
    sport: str,
    model_id: str,
    version: str,
    artifact_path: str,
    checksum: str,
    modelspec: Optional[Dict[str, Any]] = None,
) -> bool:
    """Update the registry with model artifact metadata.

    Parameters
    ----------
    registry : Dict[str, Any]
        Registry contents to update.
    sport : str
        Sport name.
    model_id : str
        Model identifier.
    version : str
        Model version string.
    artifact_path : str
        Relative or absolute path to the artifact.
    checksum : str
        SHA256 checksum of the artifact.
    modelspec : Optional[Dict[str, Any]]
        Model specification metadata.

    Returns
    -------
    bool
        True if update succeeded, False if model already exists with same checksum.
    """
    registry_key = f"{sport}:{model_id}:{version}"

    # Check if already registered with same checksum
    if registry_key in registry:
        existing = registry[registry_key]
        existing_checksum = existing.get("checksum", "")
        existing_artifact_path = existing.get("artifact_path", "")
        if existing_checksum == checksum:
            # Checksum matches - also update artifact path if different
            if existing_artifact_path != artifact_path:
                logger.info(f"Model {registry_key} has correct checksum but updating artifact_path from {existing_artifact_path} to {artifact_path}")
                registry[registry_key]["artifact_path"] = artifact_path
                registry[registry_key]["checksum"] = checksum
                registry[registry_key]["updated_at"] = datetime.now(timezone.utc).isoformat()
                return True
            else:
                logger.info(f"Model {registry_key} already registered with same checksum and path, skipping")
                return False
        else:
            logger.info(f"Model {registry_key} exists with different checksum, updating")

    # Build metadata from modelspec if available
    metadata: Dict[str, Any] = {
        "sport": sport,
        "model_id": model_id,
        "version": version,
        "artifact_path": artifact_path,
        "checksum": checksum,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    if modelspec:
        # Copy relevant fields from modelspec
        if "feature_schema_version" in modelspec:
            metadata["feature_schema_version"] = modelspec["feature_schema_version"]
        if "training_record_count" in modelspec:
            metadata["training_record_count"] = modelspec["training_record_count"]
        if "test_record_count" in modelspec:
            metadata["test_record_count"] = modelspec["test_record_count"]
        if "prediction_task" in modelspec:
            metadata["prediction_task"] = modelspec["prediction_task"]
        if "hyperparameters" in modelspec:
            metadata["hyperparameters"] = modelspec["hyperparameters"]
        if "metrics_summary" in modelspec:
            metadata["metrics_summary"] = modelspec["metrics_summary"]

    registry[registry_key] = metadata
    return True


def get_relative_artifact_path(absolute_path: Path) -> str:
    """Get relative path from project root for storage in registry.

    Parameters
    ----------
    absolute_path : Path
        Absolute path to the artifact.

    Returns
    -------
    str
        Relative path string with forward slashes (cross-platform).
    """
    try:
        rel_path = absolute_path.relative_to(PROJECT_ROOT)
        # Use forward slashes for cross-platform compatibility
        return str(rel_path).replace('\\', '/')
    except ValueError:
        return str(absolute_path).replace('\\', '/')


def run_extraction() -> Dict[str, Any]:
    """Run the model artifact extraction process.

    Returns
    -------
    Dict[str, Any]
        Summary of the extraction process.
    """
    summary: Dict[str, Any] = {
        "start_time": datetime.now(timezone.utc).isoformat(),
        "sports_scanned": [],
        "models_extracted": [],
        "models_skipped": [],
        "errors": [],
        "committed": [],
    }

    # Load existing registry
    registry = load_registry()
    initial_registry_size = len(registry)

    # Find all model artifacts
    artifacts = find_model_artifacts(SPORTS_DIR)
    summary["sports_scanned"] = list(artifacts.keys())

    # Process each sport
    for sport, artifact_paths in artifacts.items():
        if not artifact_paths:
            logger.info(f"No artifacts found for sport: {sport}")
            continue

        for artifact_path in artifact_paths:
            try:
                # Extract sport from path (already known, but verify structure)
                # Compute checksum
                checksum = compute_sha256(artifact_path)

                # Extract model_id from path
                model_id = extract_model_id_from_path(artifact_path)
                if not model_id:
                    error_msg = f"Could not extract model_id from path: {artifact_path}"
                    logger.error(error_msg)
                    summary["errors"].append(error_msg)
                    continue

                # Read modelspec.json
                modelspec = read_modelspec(artifact_path.parent)

                # Get relative artifact path
                relative_path = get_relative_artifact_path(artifact_path)

                # Default version
                version = "v1"

                # Update registry
                updated = update_registry(
                    registry=registry,
                    sport=sport,
                    model_id=model_id,
                    version=version,
                    artifact_path=relative_path,
                    checksum=checksum,
                    modelspec=modelspec,
                )

                if updated:
                    summary["models_extracted"].append({
                        "sport": sport,
                        "model_id": model_id,
                        "version": version,
                        "artifact_path": relative_path,
                        "checksum": checksum,
                    })

            except Exception as e:
                error_msg = f"Error processing {artifact_path}: {e}"
                logger.error(error_msg)
                summary["errors"].append(error_msg)

    # Save registry if changes were made
    if len(registry) > initial_registry_size:
        if save_registry(registry):
            summary["registry_updated"] = True

    # Commit changes
    try:
        # Stage changes
        subprocess.run(
            ["git", "add", str(REGISTRY_PATH)],
            cwd=str(PROJECT_ROOT),
            check=True,
            capture_output=True,
        )

        # Get list of updated/saved models for commit message
        saved_models = [f"{m['sport']}/{m['model_id']}" for m in summary["models_extracted"]]
        if saved_models:
            commit_msg = f"ci: register model artifact for {', '.join(saved_models)}"
        else:
            commit_msg = "ci: update model registry (checksum updates)"

        # Commit
        result = subprocess.run(
            ["git", "commit", "-m", commit_msg],
            cwd=str(PROJECT_ROOT),
            check=True,
            capture_output=True,
        )
        summary["committed"].append(commit_msg)
        logger.info(f"Committed changes: {commit_msg}")

    except subprocess.CalledProcessError as e:
        logger.warning(f"Git operation failed (may already be committed): {e}")
        if e.stderr:
            logger.debug(f"Git stderr: {e.stderr.decode()}")
    except Exception as e:
        logger.warning(f"Git commit failed: {e}")

    summary["end_time"] = datetime.now(timezone.utc).isoformat()
    summary["registry_entries_added"] = len(summary["models_extracted"])

    return summary


def main() -> int:
    """Main entry point.

    Returns
    -------
    int
        Exit code (0 for success, 1 for errors).
    """
    logger.info("Starting model artifact extraction")
    logger.info(f"Project root: {PROJECT_ROOT}")
    logger.info(f"Sports directory: {SPORTS_DIR}")
    logger.info(f"Registry path: {REGISTRY_PATH}")

    summary = run_extraction()

    # Print summary
    logger.info("=" * 60)
    logger.info("EXTRACTION SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Sports scanned: {summary['sports_scanned']}")
    logger.info(f"Models extracted: {summary['registry_entries_added']}")

    if summary.get("models_extracted"):
        for m in summary["models_extracted"]:
            logger.info(f"  - {m['sport']}/{m['model_id']} v{m['version']}")
            logger.info(f"    path: {m['artifact_path']}")
            logger.info(f"    checksum: {m['checksum'][:16]}...")

    if summary.get("committed"):
        logger.info(f"Committed: {summary['committed']}")

    if summary.get("errors"):
        logger.error(f"Errors encountered: {len(summary['errors'])}")
        for err in summary["errors"]:
            logger.error(f"  - {err}")

    logger.info("=" * 60)

    return 0 if not summary.get("errors") else 1


if __name__ == "__main__":
    sys.exit(main())