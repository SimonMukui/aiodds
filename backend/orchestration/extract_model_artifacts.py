#!/usr/bin/env python3
"""Model artifact extraction script for AIOdds deployment pipeline.

This script scans for model artifacts in backend/app/sports, reads modelspec.json
for metadata, generates SHA256 checksums, and updates orchestration/model_registry.json.

Path convention:
  models/{sport}/{model_id}/v1.pkl → models/basketball/basketball_baseline_logistic/v1.pkl

Usage:
    python orchestration/extract_model_artifacts.py [OPTIONS]

Options:
    --backend-dir PATH      Path to backend directory (default: auto-detect)
    --output-dir PATH       Output directory for artifacts (default: same as backend-dir/orchestration)
    --registry PATH         Path to model registry JSON (default: backend-dir/orchestration/model_registry.json)
    --force                 Force extraction even if artifacts already exist with same checksum
    --dry-run               Show what would be extracted without extracting
    --verbose               Enable verbose output (DEBUG level logging)
    --no-commit             Skip git auto-commit step
    --help                  Show this help message
"""

import argparse
import hashlib
import json
import logging
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Configure logging (will be reconfigured in main() if verbose)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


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


def find_model_artifacts(sports_dir: Path) -> dict[str, list[Path]]:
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
    artifacts: dict[str, list[Path]] = {}

    if not sports_dir.exists():
        logger.warning(f"Sports directory does not exist: {sports_dir}")
        return artifacts

    for sport_dir in sports_dir.iterdir():
        if not sport_dir.is_dir():
            continue

        sport_name = sport_dir.name
        sport_artifacts: list[Path] = []

        # Look for models/{sport}/*/*/v1.pkl structure
        models_dir = sport_dir / "models"
        if models_dir.exists() and models_dir.is_dir():
            for model_id_dir in models_dir.iterdir():
                if not model_id_dir.is_dir():
                    continue

                v1_pkl = model_id_dir / "v1.pkl"
                if v1_pkl.exists() and v1_pkl.is_file():
                    sport_artifacts.append(v1_pkl)
                    logger.info(f"Found model artifact: {v1_pkl}")

        artifacts[sport_name] = sport_artifacts

    return artifacts


def read_modelspec(model_dir: Path) -> dict[str, Any] | None:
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
        with open(modelspec_path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        logger.exception(f"Failed to parse modelspec.json: {modelspec_path}")
        return None


def extract_model_id_from_path(artifact_path: Path) -> str | None:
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


# Global configuration - will be set by parse_args()
PROJECT_ROOT: Path | None = None
SPORTS_DIR: Path | None = None
MODEL_ARCHIVES_DIR: Path | None = None
REGISTRY_PATH: Path | None = None

# CLI options
FORCE_EXTRACTION = False
DRY_RUN = False
NO_COMMIT = False


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """Parse command line arguments.

    Parameters
    ----------
    args : Optional[List[str]]
        Arguments to parse. If None, uses sys.argv.

    Returns
    -------
    argparse.Namespace
        Parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description="Extract model artifacts and update model registry",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Path convention:
  models/{sport}/{model_id}/v1.pkl → models/basketball/basketball_baseline_logistic/v1.pkl

Examples:
  %(prog)s                              Extract all models to default location
  %(prog)s --backend-dir /path/to/backend
  %(prog)s --registry ./my_registry.json --verbose
  %(prog)s --dry-run                    Preview what would be extracted
"""
    )

    parser.add_argument(
        "--backend-dir",
        type=Path,
        default=None,
        help="Path to backend directory (default: auto-detect from script location)"
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output directory for artifacts (default: backend-dir/orchestration)"
    )

    parser.add_argument(
        "--registry",
        type=Path,
        default=None,
        help="Path to model registry JSON (default: backend-dir/orchestration/model_registry.json)"
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Force extraction even if artifacts already exist with same checksum"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be extracted without extracting"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output (DEBUG level logging)"
    )

    parser.add_argument(
        "--no-commit",
        action="store_true",
        help="Skip git auto-commit step"
    )

    return parser.parse_args(args)


def configure_paths(args: argparse.Namespace) -> None:
    """Configure global paths based on arguments.

    Parameters
    ----------
    args : argparse.Namespace
        Parsed command line arguments.
    """
    global PROJECT_ROOT, SPORTS_DIR, MODEL_ARCHIVES_DIR, REGISTRY_PATH
    global FORCE_EXTRACTION, DRY_RUN, NO_COMMIT

    # Set CLI flags
    FORCE_EXTRACTION = args.force
    DRY_RUN = args.dry_run
    NO_COMMIT = args.no_commit

    # Determine project root (backend directory)
    if args.backend_dir:
        PROJECT_ROOT = args.backend_dir.resolve()
    else:
        # Auto-detect: script is in backend/orchestration, parent is backend
        PROJECT_ROOT = Path(__file__).parent.parent.resolve()

    # Set other paths
    SPORTS_DIR = PROJECT_ROOT / "app" / "sports"

    # Output directory / orchestration dir
    if args.output_dir:
        MODEL_ARCHIVES_DIR = args.output_dir.resolve()
    else:
        MODEL_ARCHIVES_DIR = PROJECT_ROOT / "orchestration"

    # Registry path
    if args.registry:
        REGISTRY_PATH = args.registry.resolve()
    else:
        REGISTRY_PATH = MODEL_ARCHIVES_DIR / "model_registry.json"

    # Configure logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Verbose logging enabled")


def load_registry() -> dict[str, Any]:
    """Load the existing model registry.

    Returns
    -------
    Dict[str, Any]
        Registry contents, empty dict if not found or invalid.
    """
    if REGISTRY_PATH is None:
        raise RuntimeError("Paths not configured. Call configure_paths() first.")

    if not REGISTRY_PATH.exists():
        logger.info(f"Registry file does not exist, creating new: {REGISTRY_PATH}")
        return {}

    try:
        with open(REGISTRY_PATH, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        logger.exception(f"Failed to parse registry file: {REGISTRY_PATH}")
        return {}


def save_registry(registry: dict[str, Any]) -> bool:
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
    if REGISTRY_PATH is None:
        raise RuntimeError("Paths not configured. Call configure_paths() first.")

    if DRY_RUN:
        logger.info(f"[DRY-RUN] Would save registry to {REGISTRY_PATH}")
        return True

    try:
        REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
            json.dump(registry, f, indent=2)
        logger.info(f"Saved registry to {REGISTRY_PATH}")
        return True
    except OSError:
        logger.exception("Failed to save registry")
        return False


def update_registry(
    registry: dict[str, Any],
    sport: str,
    model_id: str,
    version: str,
    artifact_path: str,
    checksum: str,
    modelspec: dict[str, Any] | None = None,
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
                registry[registry_key]["updated_at"] = datetime.now(UTC).isoformat()
                return True
            logger.info(f"Model {registry_key} already registered with same checksum and path, skipping")
            return False
        logger.info(f"Model {registry_key} exists with different checksum, updating")

    # Build metadata from modelspec if available
    metadata: dict[str, Any] = {
        "sport": sport,
        "model_id": model_id,
        "version": version,
        "artifact_path": artifact_path,
        "checksum": checksum,
        "created_at": datetime.now(UTC).isoformat(),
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


def get_relative_artifact_path(absolute_path: Path, root: Path) -> str:
    """Get relative path from project root for storage in registry.

    Parameters
    ----------
    absolute_path : Path
        Absolute path to the artifact.
    root : Path
        Project root path to make relative to.

    Returns
    -------
    str
        Relative path string with forward slashes (cross-platform).
    """
    try:
        rel_path = absolute_path.relative_to(root)
        # Use forward slashes for cross-platform compatibility
        return str(rel_path).replace("\\", "/")
    except ValueError:
        return str(absolute_path).replace("\\", "/")


def run_extraction() -> dict[str, Any]:
    """Run the model artifact extraction process.

    Returns
    -------
    Dict[str, Any]
        Summary of the extraction process.
    """
    if SPORTS_DIR is None or REGISTRY_PATH is None or PROJECT_ROOT is None:
        raise RuntimeError("Paths not configured. Call configure_paths() first.")

    summary: dict[str, Any] = {
        "start_time": datetime.now(UTC).isoformat(),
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
                # Compute checksum
                checksum = compute_sha256(artifact_path)

                # Extract model_id from path
                model_id = extract_model_id_from_path(artifact_path)
                if not model_id:
                    error_msg = f"Could not extract model_id from path: {artifact_path}"
                    logger.error(error_msg)
                    summary["errors"].append(error_msg)
                    continue

                # Default version
                version = "v1"

                # Check if already registered with same checksum (unless --force)
                registry_key = f"{sport}:{model_id}:{version}"
                if not FORCE_EXTRACTION and registry_key in registry:
                    existing = registry[registry_key]
                    existing_checksum = existing.get("checksum", "")
                    if existing_checksum == checksum:
                        logger.info(f"Model {registry_key} already registered with same checksum, skipping")
                        summary["models_skipped"].append({
                            "sport": sport,
                            "model_id": model_id,
                            "version": version,
                            "reason": "checksum_matches",
                        })
                        continue

                if DRY_RUN:
                    logger.info(f"[DRY-RUN] Would extract: {artifact_path}")
                    continue

                # Read modelspec.json
                modelspec = read_modelspec(artifact_path.parent)

                # Get relative artifact path
                relative_path = get_relative_artifact_path(artifact_path, PROJECT_ROOT)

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
                logger.exception(error_msg)
                summary["errors"].append(error_msg)

    # Save registry if changes were made
    if len(registry) > initial_registry_size:
        if DRY_RUN:
            logger.info(f"[DRY-RUN] Would save registry with {len(registry) - initial_registry_size} new entries")
        elif save_registry(registry):
            summary["registry_updated"] = True

    # Commit changes
    if not DRY_RUN and not NO_COMMIT:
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
            subprocess.run(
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

    summary["end_time"] = datetime.now(UTC).isoformat()
    summary["registry_entries_added"] = len(summary["models_extracted"])

    return summary


def main() -> int:
    """Main entry point.

    Returns
    -------
    int
        Exit code (0 for success, 1 for errors).
    """
    # Parse arguments
    args = parse_args()

    # Configure paths and options
    configure_paths(args)

    logger.info("Starting model artifact extraction")
    logger.info(f"Project root: {PROJECT_ROOT}")
    logger.info(f"Sports directory: {SPORTS_DIR}")
    logger.info(f"Registry path: {REGISTRY_PATH}")

    if DRY_RUN:
        logger.info("DRY-RUN mode: no changes will be made")
    if FORCE_EXTRACTION:
        logger.info("Force mode: extracting all artifacts regardless of existing checksums")
    if NO_COMMIT:
        logger.info("No-commit mode: skipping git auto-commit")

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

    if summary.get("models_skipped"):
        logger.info(f"Models skipped: {len(summary['models_skipped'])}")
        for m in summary["models_skipped"]:
            logger.info(f"  - {m['sport']}/{m['model_id']} (skipped: {m['reason']})")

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
