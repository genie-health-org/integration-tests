"""Global pytest configuration and fixtures.

This file is automatically loaded by pytest and provides shared fixtures
for all tests in the tests/ directory.
"""
import sys
from pathlib import Path

# Ensure the tests directory is in the path for imports
tests_dir = Path(__file__).parent
repo_root = tests_dir.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))
if str(tests_dir) not in sys.path:
    sys.path.insert(0, str(tests_dir))

import pytest
import structlog
import os

from config.environments import get_environment, Environment


def pytest_configure(config):
    """Configure pytest and logging."""
    # Configure structured logging
    structlog.configure(
        processors=[
            structlog.stdlib.add_log_level,
            structlog.dev.ConsoleRenderer(),
        ],
    )

    # Print environment info
    env = get_environment()
    print(f"\n{'='*60}")
    print(f"TEST ENVIRONMENT: {env.value.upper()}")
    print(f"{'='*60}\n")


def pytest_collection_modifyitems(config, items):
    """Skip tests based on environment markers."""
    env = get_environment()

    skip_gcp = pytest.mark.skip(reason="GCP-only test, running in local environment")
    skip_local = pytest.mark.skip(reason="Local-only test, running in GCP environment")

    for item in items:
        if env == Environment.LOCAL and "gcp_only" in item.keywords:
            item.add_marker(skip_gcp)
        elif env == Environment.GCP and "local_only" in item.keywords:
            item.add_marker(skip_local)


# Note: Sub-package conftests are auto-discovered by pytest
