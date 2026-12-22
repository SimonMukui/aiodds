#!/usr/bin/env python3
"""AIOdds Quick Check - Fast validation of project state."""

import subprocess
import sys
from pathlib import Path


def quick_pytest():
    """Quick test check."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/unit/test_tennis_baseline_engine.py",
         "tests/unit/test_tennis_features.py", "-q"],
        cwd="c:/Users/Pace/Documents/AIOdds/backend",
        capture_output=True, text=True
    )
    return result.returncode == 0


def quick_ruff():
    """Quick ruff check."""
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "check",
         "tests/unit/test_tennis_baseline_engine.py",
         "tests/unit/test_tennis_features.py"],
        cwd="c:/Users/Pace/Documents/AIOdds",
        capture_output=True, text=True
    )
    return result.returncode == 0


def main():
    """Run quick checks."""
    print("AIOdds Quick Check")
    print()

    checks = [
        ("Tests", quick_pytest),
        ("Ruff", quick_ruff),
    ]

    results = []
    for name, func in checks:
        result = func()
        results.append(result)
        status = "✓" if result else "✗"
        print(f"{status} {name}")

    print()
    if all(results):
        print("All checks passed!")
        return 0
    else:
        print("Some checks failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())