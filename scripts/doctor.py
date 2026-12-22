#!/usr/bin/env python3
"""AIOdds Repository Doctor - Validates environment and checks project health."""

import subprocess
import sys
from pathlib import Path


def run_command(cmd, cwd=None):
    """Run a command and return (success, output)."""
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    return result.returncode == 0, result.stdout + result.stderr


def check_python_version():
    """Check Python version compatibility."""
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} compatible")
        return True
    print(f"✗ Python {version.major}.{version.minor}.{version.micro} too old, need 3.10+")
    return False


def check_dependencies():
    """Check if required packages are installed."""
    required = ["fastapi", "sqlalchemy", "uvicorn", "pytest"]
    all_ok = True
    for pkg in required:
        ok, _ = run_command([sys.executable, "-m", "pip", "show", pkg])
        if pkg in ok:
            print(f"✓ {pkg} installed")
        else:
            print(f"✗ {pkg} not installed")
            all_ok = False
    return all_ok


def check_ruff():
    """Check ruff linting."""
    ok, output = run_command([sys.executable, "-m", "ruff", "check", "--version"])
    if ok:
        print(f"✓ ruff available: {output.strip()}")
        return True
    print("✗ ruff not available")
    return False


def check_tests():
    """Run the test suite."""
    ok, output = run_command(
        [sys.executable, "-m", "pytest", "tests/unit/", "-v"],
        cwd="c:/Users/Pace/Documents/AIOdds/backend"
    )
    if ok:
        print("✓ All tests passed")
        return True
    print("✗ Some tests failed")
    # Show summary
    for line in output.split('\n'):
        if 'PASSED' in line or 'FAILED' in line or 'ERROR' in line:
            print(f"  {line.strip()}")
    return False


def main():
    """Run the full health check."""
    print("=" * 60)
    print("AIOdds Repository Doctor")
    print("=" * 60)
    print()

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("ruff Linting", check_ruff),
        ("Test Suite", check_tests),
    ]

    print()
    print("=" * 60)
    results = [name for name, func in checks if func()]
    print(f"Checks passed: {len(results)}/{len(checks)}")

    if len(results) == len(checks):
        print("✓ Repository is healthy!")
        return 0
    else:
        print("✗ Issues found - see details above")
        return 1


if __name__ == "__main__":
    sys.exit(main())