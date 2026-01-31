"""E2E test fixtures.

Provides fixtures for setting up demo data and WebSocket connections
for end-to-end testing scenarios.
"""
import pytest
import pytest_asyncio
from uuid import uuid4
from typing import AsyncGenerator

from config.test_accounts import (
    CONSUMER_ACCOUNT,
    PROVIDER_HEALTH_ACCOUNT,
    PROVIDER_LIFE_ACCOUNT,
    ADMIN_ACCOUNT,
    DEFAULT_TEST_LOCATION,
)
from utils.api_client import APIClient
from utils.websocket_client import WebSocketTestClient


@pytest_asyncio.fixture
async def demo_providers():
    """Generate demo providers for E2E tests.

    Creates test providers at the default test location and
    cleans them up after the test completes.
    """
    scenario_id = f"e2e_test_{uuid4().hex[:8]}"

    # Create client within the fixture
    async with APIClient(account=ADMIN_ACCOUNT) as admin_client:
        # Generate providers using admin demo API
        response = await admin_client.post(
            "/api/admin/v1/demo/providers/generate",
            json_data={
                "location": {
                    "latitude": DEFAULT_TEST_LOCATION["latitude"],
                    "longitude": DEFAULT_TEST_LOCATION["longitude"],
                },
                "service_types": ["doctor", "plumber"],
                "count": 3,
                "radius_km": 5.0,
                "scenario_id": scenario_id,
            },
        )

        providers = []
        if response.status_code == 200:
            data = response.json()
            providers = data.get("providers", [])

        yield {
            "providers": providers,
            "scenario_id": scenario_id,
            "location": DEFAULT_TEST_LOCATION,
        }

        # Cleanup after test
        await admin_client.delete(
            "/api/admin/v1/demo/data",
            params={"scenario_id": scenario_id},
        )


@pytest_asyncio.fixture
async def consumer_websocket():
    """WebSocket connection as a consumer user.

    Connects as a new user ID for isolation between tests.
    """
    user_id = str(uuid4())
    client = WebSocketTestClient(user_id, account=CONSUMER_ACCOUNT, is_provider=False)

    try:
        await client.connect()
        yield client
    finally:
        await client.close()


@pytest_asyncio.fixture
async def provider_websocket():
    """WebSocket connection as a health provider.

    Uses the health.doctor test account.
    """
    # Use the actual provider ID from the test account
    provider_id = "health.doctor"
    client = WebSocketTestClient(
        provider_id, account=PROVIDER_HEALTH_ACCOUNT, is_provider=True
    )

    try:
        await client.connect()
        yield client
    finally:
        await client.close()


@pytest_asyncio.fixture
async def test_location():
    """Provide default test location for E2E tests."""
    return DEFAULT_TEST_LOCATION.copy()
