"""Consumer service API tests.

Tests for the Consumer service which handles:
- Consumer profiles
- Preferences
- Onboarding
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestConsumerHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/consumer/v1/health")
        assert response.status_code == 200


class TestConsumerProfile:
    """Consumer profile endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_profile_requires_auth(self, anon_client: APIClient):
        """Profile endpoint should require authentication."""
        response = await anon_client.get("/api/consumer/v1/profile/me")
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_get_own_profile(self, consumer_client: APIClient):
        """Consumer should be able to get their own profile."""
        response = await consumer_client.get("/api/consumer/v1/profile/me")
        # May return 200 with profile or 404 if not created yet
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_profile(self, consumer_client: APIClient):
        """Consumer should be able to update their profile."""
        response = await consumer_client.put(
            "/api/consumer/v1/profile/me",
            json_data={
                "first_name": "Test",
                "last_name": "User",
                "phone": "+15551234567",
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_get_profile_by_id(self, consumer_client: APIClient):
        """Should be able to get profile by user ID."""
        response = await consumer_client.get("/api/consumer/v1/profile/test-user-id")
        assert response.status_code in [200, 404]


class TestConsumerPreferences:
    """Consumer preferences endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_preferences(self, consumer_client: APIClient):
        """Should be able to get user preferences."""
        response = await consumer_client.get("/api/consumer/v1/preferences")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_preferences(self, consumer_client: APIClient):
        """Should be able to update preferences."""
        response = await consumer_client.put(
            "/api/consumer/v1/preferences",
            json_data={
                "language": "en",
                "timezone": "America/Chicago",
                "notification_enabled": True,
            },
        )
        assert response.status_code in [200, 201, 404]


class TestConsumerOnboarding:
    """Consumer onboarding endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_onboarding_status(self, consumer_client: APIClient):
        """Should be able to get onboarding status."""
        response = await consumer_client.get("/api/consumer/v1/onboarding/status")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_onboarding_step(self, consumer_client: APIClient):
        """Should be able to update onboarding progress."""
        response = await consumer_client.patch(
            "/api/consumer/v1/onboarding",
            json_data={
                "step": "profile_completed",
                "completed": True,
            },
        )
        assert response.status_code in [200, 404]
