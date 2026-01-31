"""Test configuration package."""
from .environments import get_environment, get_config, Environment, EnvironmentConfig
from .test_accounts import (
    CONSUMER_ACCOUNT,
    LIFE_CONSUMER_ACCOUNT,
    PROVIDER_HEALTH_ACCOUNT,
    PROVIDER_LIFE_ACCOUNT,
    ADMIN_ACCOUNT,
    DEFAULT_TEST_LOCATION,
    TestAccount,
)
from .services import SERVICES, get_service_url

__all__ = [
    "get_environment",
    "get_config",
    "Environment",
    "EnvironmentConfig",
    "CONSUMER_ACCOUNT",
    "LIFE_CONSUMER_ACCOUNT",
    "PROVIDER_HEALTH_ACCOUNT",
    "PROVIDER_LIFE_ACCOUNT",
    "ADMIN_ACCOUNT",
    "DEFAULT_TEST_LOCATION",
    "TestAccount",
    "SERVICES",
    "get_service_url",
]
