#!/usr/bin/env python3
"""Model artifact extraction script for AIOdds deployment pipeline.

This script extracts .pkl model artifacts, computes SHA-256 checksums,
updates the model registry, and prepares artifacts for deployment.
"""

import argparse
import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 checksum of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def find_model_artifacts(backend_dir: Path) -> Dict[str, Path]:
    """Find all .pkl model artifacts in the backend directory.

    Returns a dict mapping model keys to their file paths.
    """
    models = {}

    # Model locations by sport
    model_patterns = [
        "app/sports/basketball/models/**/v*.pkl",
        "app/sports/cricket/models/**/v*.pkl",
        "app/sports/volleyball/models/**/v*.pkl",
    ]

    for pattern in model_patterns:
        for model_file in backend_dir.glob(pattern):
            # Extract sport and model name from path
            # e.g., app/sports/basketball/models/basketball_baseline_logistic/v1.pkl
            parts = model_file.parts
            sport_idx = parts.index("sports") + 1
            sport = parts[sport_idx]
            model_dir = parts[-2]  # e.g., basketball_baseline_logistic

            # Extract version from filename or directory
            version = model_file.stem  # e.g., "v1"

            model_key = f"{sport}:{model_dir}:{version}"
            models[model_key] = model_file

    return models


def load_model_registry(registry_path: Path) -> Dict[str, Any]:
    """Load the model registry JSON file."""
    if registry_path.exists():
        with open(registry_path, "r") as f:
            return json.load(f)
    return {}


def update_model_registry(
    registry: Dict[str, Any],
    model_key: str,
    artifact_path: str,
    checksum: str,
    registry_path: Path
) -> None:
    """Update a model entry in the registry with artifact info."""
    if model_key in registry:
        registry[model_key]["artifact_path"] = artifact_path
        registry[model_key]["checksum"] = checksum
        registry[model_key]["verification_status"] = "ARTIFACT_VERIFIED"
        registry[model_key]["lifecycle_status"] = "PROD_READY"
        registry[model_key]["created_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "+00:00")


def extract_and_register(
    backend_dir: Path,
    output_dir: Path,
    registry_path: Path,
    force: bool = False
) -> Dict[str, Any]:
    """Extract model artifacts and update registry.

    Args:
        backend_dir: Path to backend directory
        output_dir: Path to output artifacts directory
        registry_path: Path to model_registry.json
        force: Force extraction even if artifacts exist

    Returns:
        Dictionary with extraction results
    """
    results = {
        "extracted": [],
        "skipped": [],
        "errors": [],
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "+00:00")
    }

    # Find all model artifacts
    models = find_model_artifacts(backend_dir)

    if not models:
        results["errors"].append("No model artifacts found")
        return results

    # Load current registry
    registry = load_model_registry(registry_path)

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Process each model
    for model_key, model_path in models.items():
        try:
            # Compute checksum
            checksum = compute_sha256(model_path)

            # Determine output path
            output_subdir = output_dir / "models" / model_path.parent.name
            output_subdir.mkdir(parents=True, exist_ok=True)

            output_file = output_subdir / model_path.name

            # Copy artifact
            if force or not output_file.exists():
                shutil.copy2(model_path, output_file)
                results["extracted"].append({
                    "model_key": model_key,
                    "source": str(model_path),
                    "destination": str(output_file),
                    "checksum": checksum,
                    "size_bytes": output_file.stat().st_size
                })
            else:
                results["skipped"].append({
                    "model_key": model_key,
                    "path": str(output_file),
                    "reason": "already exists and force=False"
                })

            # Update registry
            relative_path = f"artifacts/models/{model_path.parent.name}/{model_path.name}"
            update_model_registry(registry, model_key, relative_path, checksum, registry_path)

        except Exception as e:
            results["errors"].append({
                "model_key": model_key,
                "error": str(e)
            })

    # Write updated registry
    with open(registry_path, "w") as f:
        json.dump(registry, f, indent=2)

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Extract model artifacts for deployment"
    )
    parser.add_argument(
        "--backend-dir",
        type=Path,
        default=Path("backend"),
        help="Path to backend directory (default: backend)"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts"),
        help="Output directory for artifacts (default: artifacts)"
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path("backend/orchestration/model_registry.json"),
        help="Path to model registry JSON (default: backend/orchestration/model_registry.json)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force extraction even if artifacts exist"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be extracted without actually extracting"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    if args.verbose:
        print(f"Backend directory: {args.backend_dir}")
        print(f"Output directory: {args.output_dir}")
        print(f"Registry: {args.registry}")
        print()

    models = find_model_artifacts(args.backend_dir)

    if not models:
        print("No model artifacts found")
        return 1

    print(f"Found {len(models)} model artifacts:")
    for key, path in models.items():
        print(f"  {key}: {path}")
    print()

    if args.dry_run:
        print("Dry run complete - no artifacts extracted")
        return 0

    results = extract_and_register(
        args.backend_dir,
        args.output_dir,
        args.registry,
        force=args.force
    )

    print(f"Extracted: {len(results['extracted'])} models")
    for item in results["extracted"]:
        print(f"  {item['model_key']}: {item['checksum'][:16]}...")

    if results["skipped"]:
        print(f"\nSkipped: {len(results['skipped'])} models")
        for item in results["skipped"]:
            print(f"  {item['model_key']}: {item['reason']}")

    if results["errors"]:
        print(f"\nErrors: {len(results['errors'])}")
        for item in results["errors"]:
            print(f"  {item['model_key']}: {item['error']}")
        return 1

    print(f"\nRegistry updated: {args.registry}")
    return 0


if __name__ == "__main__":
    exit(main())