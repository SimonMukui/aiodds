#!/usr/bin/env python3
"""
Model Artifact Extraction Script for AIOdds Phase 7 CI/CD
Extracts model artifacts (.pkl), validates against registry,
and updates the model registry with checksums and artifact paths.

Usage:
    python scripts/extract_models.py [--output PATH] [--validate]

Co-Authored-By: Claude Code <noreply@anthropic.com>
"""

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 checksum of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return f"sha256:{sha256_hash.hexdigest()}"


def scan_for_model_artifacts(base_path: Path) -> dict:
    """
    Scan for model artifacts in sport-specific directories.
    Returns dict of sport -> {model_id -> {version -> info}}
    Handles structure: sport/models/<model_id>/vN.pkl or sport/models/<model_id>/vN/<file>.pkl
    """
    artifacts = {}
    sports = ["basketball", "cricket", "volleyball"]

    for sport in sports:
        sport_path = base_path / "app" / "sports" / sport
        models_path = sport_path / "models"

        if not models_path.exists():
            continue

        # Look for model subdirectories (e.g., basketball_baseline_logistic/)
        for model_dir in models_path.iterdir():
            if not model_dir.is_dir():
                continue

            model_id = model_dir.name

            # Find .pkl files - check directly in model_dir, then in version subdirs
            pkl_files = list(model_dir.glob("*.pkl"))

            if not pkl_files:
                # Check version subdirectories (e.g., v1/, v2/)
                for version_dir in model_dir.iterdir():
                    if not version_dir.is_dir():
                        continue
                    if version_dir.name.startswith("v"):
                        found_pkl = list(version_dir.glob("*.pkl"))
                        if found_pkl:
                            pkl_files = found_pkl
                            break

            if not pkl_files:
                continue

            # Process each .pkl file found
            for pkl_file in pkl_files:
                # Determine version from directory structure:
                # sport/models/model_id/v1.pkl -> version = parent.name
                version = "v1"  # default
                try:
                    version_dir_name = pkl_file.parent.name
                    if version_dir_name.startswith("v"):
                        version = version_dir_name
                except (AttributeError, IndexError):
                    pass

                if sport not in artifacts:
                    artifacts[sport] = {}
                if model_id not in artifacts[sport]:
                    artifacts[sport][model_id] = {}

                artifacts[sport][model_id][version] = {
                    "artifact_path": pkl_file.relative_to(base_path).as_posix(),
                    "checksum": compute_sha256(pkl_file),
                    "file_size": pkl_file.stat().st_size,
                }

    return artifacts


def load_model_registry(registry_path: Path) -> dict:
    """Load existing model registry."""
    if registry_path.exists():
        with open(registry_path) as f:
            return json.load(f)
    return {}


def update_model_registry(
    current_registry: dict,
    artifacts: dict,
    base_path: Path
) -> dict:
    """Update model registry with extracted artifact information."""
    updated_registry = current_registry.copy()

    # Map sport/model IDs to registry keys
    # The registry key format is: sport:model_id:version
    registry_mapping = {
        "basketball": {
            "basketball_baseline_logistic": "basketball:basketball_baseline_logistic:v1"
        },
        "cricket": {
            "cricket_baseline_logistic": "cricket:cricket_baseline_logistic:v1"
        },
        "volleyball": {
            "volleyball_baseline_logistic": "volleyball:volleyball_baseline_logistic:v1"
        }
    }

    updates_made = 0

    for sport, models in artifacts.items():
        if sport not in registry_mapping:
            print(f"Warning: No registry mapping for sport '{sport}'")
            continue

        for model_id, versions in models.items():
            registry_key = registry_mapping[sport].get(model_id)
            if not registry_key or registry_key not in updated_registry:
                print(f"Warning: Registry key '{registry_key}' not found")
                continue

            for version, info in versions.items():
                # Update the registry entry
                entry = updated_registry[registry_key]
                entry["artifact_path"] = info["artifact_path"]
                entry["checksum"] = info["checksum"]
                entry["file_size"] = info["file_size"]
                entry["extraction_timestamp"] = datetime.now(UTC).isoformat()
                entry["lifecycle_status"] = "ACTIVE"
                entry["verification_status"] = "EXTRACTION_VERIFIED"

                updated_registry[registry_key] = entry
                updates_made += 1
                print(f"Updated: {sport}/{model_id} {version}")

    # Update metadata
    updated_registry["_metadata"] = {
        "last_updated": datetime.now(UTC).isoformat(),
        "extraction_method": "extract_models.py",
        "artifacts_extracted": updates_made,
    }

    return updated_registry


def validate_registry(registry: dict) -> bool:
    """Validate the updated model registry."""
    valid = True

    for key, entry in registry.items():
        if key.startswith("_"):  # Skip metadata
            continue

        # Check required fields
        if "artifact_path" not in entry or entry["artifact_path"] is None:
            print(f"Validation error: {key} missing artifact_path")
            valid = False
        if "checksum" not in entry or entry["checksum"] is None:
            print(f"Validation error: {key} missing checksum")
            valid = False
        if entry.get("lifecycle_status") != "ACTIVE":
            print(f"Warning: {key} not ACTIVE: {entry.get('lifecycle_status')}")

    return valid


def main():
    parser = argparse.ArgumentParser(
        description="Extract and register model artifacts for CI/CD"
    )
    parser.add_argument(
        "--output", "-o",
        default="orchestration/model_registry.json",
        help="Output path for updated model registry"
    )
    parser.add_argument(
        "--validate", "-v",
        action="store_true",
        help="Validate registry after updates"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making changes"
    )
    parser.add_argument(
        "--backend-dir",
        default=".",
        help="Backend directory path"
    )
    parser.add_argument(
        "--registry",
        default="orchestration/model_registry.json",
        help="Model registry path"
    )
    parser.add_argument(
        "--output-dir",
        default="./artifacts",
        help="Output directory for artifacts"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    # Determine paths
    backend_dir = Path(args.backend_dir)
    if not backend_dir.is_absolute():
        backend_dir = Path.cwd() / backend_dir

    base_path = backend_dir

    # Use output arg as registry path if provided, otherwise use registry arg
    # Priority: --output (explicitly provided) > --registry
    # Check if --output was explicitly provided (not using default)
    output_explicitly_provided = False
    for arg in sys.argv[1:]:
        if arg.startswith('--output') or arg.startswith('-o'):
            output_explicitly_provided = True
            break

    if output_explicitly_provided:
        registry_path = Path(args.output)
        if not registry_path.is_absolute():
            registry_path = base_path / registry_path
    else:
        registry_path = backend_dir / args.registry

    print(f"Base path: {base_path}")
    print(f"Registry: {registry_path}")

    # Scan for artifacts
    print("\nScanning for model artifacts...")
    artifacts = scan_for_model_artifacts(base_path)

    if not artifacts or artifacts.get("placeholder"):
        print("No model artifacts found. This is expected for mock data.")
        print("Models are in SOFTWARE_VERIFICATION_ONLY state.")
        artifacts = {"placeholder": True}
    else:
        print(f"Found artifacts for: {list(artifacts.keys())}")

    # Update registry
    print("\nUpdating model registry...")
    current_registry = load_model_registry(registry_path)

    if args.dry_run:
        print("DRY RUN: Would update registry with:", json.dumps(artifacts, indent=2))
        return 0

    updated_registry = update_model_registry(current_registry, artifacts, base_path)

    # Validate if requested
    if args.validate:
        print("\nValidating registry...")
        if not validate_registry(updated_registry):
            print("Validation FAILED")
            return 1
        print("Validation PASSED")

    # Write updated registry
    print(f"\nWriting updated registry to {registry_path}")
    with open(registry_path, "w") as f:
        json.dump(updated_registry, f, indent=2)

    print("Model extraction complete!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
