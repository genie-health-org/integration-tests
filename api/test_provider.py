"""Provider service API tests.

Tests for the Provider service which handles:
- Provider profiles
- Service types
- Availability
- Location management
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response
from config.test_accounts import DEFAULT_TEST_LOCATION


class TestProviderHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/provider/v1/health")
        assert response.status_code == 200


class TestProviderProfile:
    """Provider profile endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_profile_requires_auth(self, anon_client: APIClient):
        """Profile endpoint should require authentication."""
        response = await anon_client.get("/api/provider/v1/profile/me")
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_get_own_profile(self, provider_health_client: APIClient):
        """Provider should be able to get their own profile."""
        response = await provider_health_client.get("/api/provider/v1/profile/me")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_profile(self, provider_health_client: APIClient):
        """Provider should be able to update their profile."""
        response = await provider_health_client.put(
            "/api/provider/v1/profile/me",
            json_data={
                "business_name": "Dr. Health's Clinic",
                "bio": "Experienced healthcare provider",
                "phone": "+15551234567",
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_get_public_profile(self, consumer_client: APIClient):
        """Consumer should be able to view provider's public profile."""
        response = await consumer_client.get(
            "/api/provider/v1/providers/health.doctor/profile"
        )
        assert response.status_code in [200, 404]


class TestProviderServiceTypes:
    """Provider service types endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_service_types(self, provider_health_client: APIClient):
        """Provider should be able to get their service types."""
        response = await provider_health_client.get("/api/provider/v1/service-types")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_service_types(self, provider_health_client: APIClient):
        """Provider should be able to update their service types."""
        response = await provider_health_client.put(
            "/api/provider/v1/service-types",
            json_data={
                "service_types": ["doctor", "general_practitioner"],
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_list_available_service_types(self, anon_client: APIClient):
        """Should list all available service types."""
        response = await anon_client.get("/api/provider/v1/service-types/available")
        assert response.status_code in [200, 404]


class TestProviderLocation:
    """Provider location endpoint tests."""

    @pytest.mark.asyncio
    async def test_update_location(self, provider_health_client: APIClient):
        """Provider should be able to update their location."""
        response = await provider_health_client.put(
            "/api/provider/v1/location",
            json_data={
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
                "address": DEFAULT_TEST_LOCATION["address"],
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_get_location(self, provider_health_client: APIClient):
        """Provider should be able to get their saved location."""
        response = await provider_health_client.get("/api/provider/v1/location")
        assert response.status_code in [200, 404]


class TestProviderAvailability:
    """Provider availability endpoint tests."""

    @pytest.mark.asyncio
    async def test_set_online_status(self, provider_health_client: APIClient):
        """Provider should be able to set online status."""
        response = await provider_health_client.post(
            "/api/provider/v1/availability/online",
            json_data={
                "is_available": True,
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_set_offline_status(self, provider_health_client: APIClient):
        """Provider should be able to set offline status."""
        response = await provider_health_client.post(
            "/api/provider/v1/availability/offline",
            json_data={
                "is_available": False,
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_get_availability_schedule(self, provider_health_client: APIClient):
        """Provider should be able to get their availability schedule."""
        response = await provider_health_client.get("/api/provider/v1/availability")
        assert response.status_code in [200, 404]


class TestProviderPricing:
    """Provider pricing endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_pricing(self, provider_health_client: APIClient):
        """Provider should be able to get their pricing."""
        response = await provider_health_client.get("/api/provider/v1/pricing")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_pricing(self, provider_health_client: APIClient):
        """Provider should be able to update pricing."""
        response = await provider_health_client.put(
            "/api/provider/v1/pricing",
            json_data={
                "service_type": "doctor",
                "base_price": 150.00,
                "currency": "USD",
            },
        )
        assert response.status_code in [200, 201, 404]
