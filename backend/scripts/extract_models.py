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
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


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
    """
    artifacts = {}

    # Known sport directories
    sports = ["basketball", "cricket", "volleyball"]

    for sport in sports:
        sport_path = base_path / "sport" / sport
        models_path = sport_path / "models"

        if not models_path.exists():
            continue

        # Look for model version directories (v1, v2, etc.)
        for model_dir in models_path.iterdir():
            if model_dir.is_dir() and model_dir.name.startswith("v"):
                version = model_dir.name
                model_id = model_dir.name

                # Find .pkl files
                pkl_files = list(model_dir.glob("*.pkl"))
                for pkl_file in pkl_files:
                    if sport not in artifacts:
                        artifacts[sport] = {}
                    if model_id not in artifacts[sport]:
                        artifacts[sport][model_id] = {}

                    artifacts[sport][model_id][version] = {
                        "artifact_path": str(pkl_file.relative_to(base_path)),
                        "checksum": compute_sha256(pkl_file),
                        "file_size": pkl_file.stat().st_size,
                    }

    return artifacts


def load_model_registry(registry_path: Path) -> dict:
    """Load existing model registry."""
    if registry_path.exists():
        with open(registry_path, "r") as f:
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
                entry["extraction_timestamp"] = datetime.now(timezone.utc).isoformat()
                entry["lifecycle_status"] = "ACTIVE"
                entry["verification_status"] = "EXTRACTION_VERIFIED"

                updated_registry[registry_key] = entry
                updates_made += 1
                print(f"Updated: {sport}/{model_id} {version}")

    # Update metadata
    updated_registry["_metadata"] = {
        "last_updated": datetime.now(timezone.utc).isoformat(),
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

    args = parser.parse_args()

    # Determine paths
    script_dir = Path(__file__).parent
    base_path = script_dir.parent  # backend directory
    registry_path = base_path / args.output

    print(f"Base path: {base_path}")
    print(f"Registry: {registry_path}")

    # Scan for artifacts
    print("\nScanning for model artifacts...")
    artifacts = scan_for_model_artifacts(base_path)

    if not artifacts:
        print("No model artifacts found. This is expected for mock data.")
        print("Models are in SOFTWARE_VERIFICATION_ONLY state.")
        # Create placeholder entry for CI/CD tracking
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