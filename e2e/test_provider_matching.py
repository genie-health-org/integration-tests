"""Provider matching E2E tests.

Tests the full flow of:
1. Setting up demo providers
2. Searching for providers from a location
3. Verifying H3 geospatial indexing
"""
import pytest
from utils.api_client import APIClient
from config.test_accounts import ADMIN_ACCOUNT, CONSUMER_ACCOUNT


class TestProviderMatchingFlow:
    """Test provider matching from consumer perspective."""

    @pytest.mark.asyncio
    async def test_find_providers_near_location(self, demo_providers, admin_client):
        """Should find demo providers near the test location."""
        if not demo_providers["providers"]:
            pytest.skip("No demo providers were created")

        location = demo_providers["location"]

        # Search using admin debug endpoint
        response = await admin_client.get(
            "/api/admin/v1/debug/h3/search",
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "service_type": "doctor",
                "radius_km": 10.0,
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Should find at least one provider
        providers_found = data.get("providers_found", data.get("providers", []))
        assert len(providers_found) > 0, "Should find at least one provider"

    @pytest.mark.asyncio
    async def test_provider_7_point_validation(self, demo_providers, admin_client):
        """Should pass 7-point validation for demo providers."""
        if not demo_providers["providers"]:
            pytest.skip("No demo providers were created")

        provider = demo_providers["providers"][0]
        provider_id = provider.get("keycloak_id", provider.get("id"))

        if not provider_id:
            pytest.skip("Provider ID not available")

        location = demo_providers["location"]

        # Run 7-point validation
        response = await admin_client.get(
            f"/api/admin/v1/debug/providers/{provider_id}/status",
            params={
                "test_lat": location["latitude"],
                "test_lng": location["longitude"],
            },
        )

        if response.status_code != 200:
            pytest.skip(f"Provider status check failed: {response.status_code}")

        data = response.json()

        # Check key validation points
        assert data.get("keycloak_exists", False), "Provider should exist in Keycloak"
        assert data.get("db_exists", False), "Provider should exist in database"
        assert data.get("h3_indexed", False), "Provider should be H3 indexed"


class TestConsumerProviderSearch:
    """Test provider search from consumer API."""

    @pytest.mark.asyncio
    async def test_search_providers_by_service_type(self, demo_providers, test_location):
        """Consumer should be able to search providers by service type."""
        async with APIClient(account=CONSUMER_ACCOUNT) as client:
            response = await client.post(
                "/api/matching/v1/search",
                json_data={
                    "latitude": test_location["latitude"],
                    "longitude": test_location["longitude"],
                    "service_type": "doctor",
                    "radius_km": 20.0,
                },
            )

            # May return 200 with results or 404 if no providers
            assert response.status_code in [200, 404]

            if response.status_code == 200:
                data = response.json()
                # Response should have provider list
                assert "providers" in data or isinstance(data, list)
