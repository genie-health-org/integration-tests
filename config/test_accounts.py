"""Test account credentials.

Source: docs/TEST_ACCOUNTS.md

WARNING: These accounts are for development and testing only.
Never use these credentials in production environments.
"""
from dataclasses import dataclass


@dataclass
class TestAccount:
    """Test account configuration."""
    username: str
    password: str
    email: str
    role: str  # 'consumer', 'provider', 'admin'
    client_id: str  # Keycloak client


# Primary test accounts (credentials from config/keycloak/genie-realm.json)
CONSUMER_ACCOUNT = TestAccount(
    username="health.patient",  # From realm JSON - health consumer
    password="test123",
    email="patient@genie.dev",
    role="consumer",
    client_id="health-consumer-app",  # Keycloak client ID for health consumer
)

PROVIDER_HEALTH_ACCOUNT = TestAccount(
    username="health.doctor",
    password="test123",  # From realm JSON
    email="doctor@genie.dev",
    role="provider",
    client_id="health-provider-app",  # Keycloak client ID for health provider
)

PROVIDER_LIFE_ACCOUNT = TestAccount(
    username="life.provider",
    password="test123",  # From realm JSON
    email="lifepro@genie.dev",
    role="provider",
    client_id="life-provider-app",  # Keycloak client ID for life provider
)

# Life consumer test account
LIFE_CONSUMER_ACCOUNT = TestAccount(
    username="life.user",
    password="test123",
    email="lifeuser@genie.dev",
    role="consumer",
    client_id="life-consumer-app",
)

ADMIN_ACCOUNT = TestAccount(
    username="admin",
    password="admin123",  # From config/keycloak/genie-realm.json
    email="admin@genie.dev",
    role="admin",
    client_id="admin-app",
)

# Test location (Kansas City area - Overland Park, KS)
# All test providers are seeded around this location
DEFAULT_TEST_LOCATION = {
    "latitude": 38.8751,
    "longitude": -94.6636,
    "address": "Overland Park, KS",
}

# Support account
SUPPORT_ACCOUNT = TestAccount(
    username="support",
    password="test123",
    email="support@genie.dev",
    role="support",
    client_id="admin-app",
)
