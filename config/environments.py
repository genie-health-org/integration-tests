"""Environment configuration for test execution.

Switch between local and GCP environments using TEST_ENV environment variable:
    TEST_ENV=local pytest tests/ -v
    TEST_ENV=gcp pytest tests/ -v
"""
from enum import Enum
from dataclasses import dataclass
import os


class Environment(Enum):
    """Test environment options."""
    LOCAL = "local"
    GCP = "gcp"


@dataclass
class EnvironmentConfig:
    """Configuration for a test environment."""
    name: str
    api_base_url: str
    ws_base_url: str
    keycloak_url: str
    keycloak_realm: str = "genie"


ENVIRONMENTS: dict[Environment, EnvironmentConfig] = {
    Environment.LOCAL: EnvironmentConfig(
        name="local",
        api_base_url="http://localhost",
        ws_base_url="ws://localhost",
        keycloak_url="http://localhost/auth",
    ),
    Environment.GCP: EnvironmentConfig(
        name="gcp",
        api_base_url="https://api.genie-care.com",
        ws_base_url="wss://api.genie-care.com",
        keycloak_url="https://login.genie-care.com",
    ),
}


def get_environment() -> Environment:
    """Get current test environment from TEST_ENV variable.

    Defaults to GCP as that's the priority environment for testing.
    """
    env_name = os.getenv("TEST_ENV", "gcp").lower()
    try:
        return Environment(env_name)
    except ValueError:
        print(f"Warning: Unknown TEST_ENV '{env_name}', defaulting to GCP")
        return Environment.GCP


def get_config() -> EnvironmentConfig:
    """Get configuration for current environment."""
    return ENVIRONMENTS[get_environment()]
