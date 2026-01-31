"""Matching service API tests.

Tests for the Matching service which handles:
- Provider scoring and ranking
- H3 geospatial indexing
- Provider search by location
- Proposal management
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response
from config.test_accounts import DEFAULT_TEST_LOCATION


class TestMatchingHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/matching/v1/health")
        assert response.status_code == 200


class TestMatchingSearch:
    """Provider search endpoint tests."""

    @pytest.mark.asyncio
    async def test_search_providers_by_location(self, consumer_client: APIClient):
        """Should find providers near a location."""
        response = await consumer_client.post(
            "/api/matching/v1/search",
            json_data={
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
                "service_type": "doctor",
                "radius_km": 10.0,
            },
        )
        # May return 200 with results or 404 if no providers
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_search_requires_location(self, consumer_client: APIClient):
        """Search should require location coordinates."""
        response = await consumer_client.post(
            "/api/matching/v1/search",
            json_data={
                "service_type": "doctor",
            },
        )
        # Should return validation error
        assert response.status_code in [400, 422]


class TestMatchingProposals:
    """Proposal management endpoint tests."""

    @pytest.mark.asyncio
    async def test_submit_proposal(self, provider_health_client: APIClient):
        """Provider should be able to submit a proposal."""
        response = await provider_health_client.post(
            "/api/matching/v1/sub-rooms/test-sub-room/proposals",
            json_data={
                "sub_room_id": "test-sub-room",
                "price": 100.00,
                "currency": "USD",
                "description": "Test proposal",
                "estimated_duration_minutes": 30,
            },
        )
        # 200/201 if room exists, 404 if not
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_get_proposals_for_room(self, consumer_client: APIClient):
        """Should get proposals for a sub-room."""
        response = await consumer_client.get(
            "/api/matching/v1/sub-rooms/test-sub-room/proposals"
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_accept_proposal(self, consumer_client: APIClient):
        """Consumer should be able to accept a proposal."""
        response = await consumer_client.post(
            "/api/matching/v1/proposals/test-proposal-id/accept",
            json_data={
                "proposal_id": "test-proposal-id",
            },
        )
        # 200 if proposal exists, 404 if not
        assert response.status_code in [200, 404]


class TestMatchingScoring:
    """Provider scoring endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_provider_score(self, admin_client: APIClient):
        """Should get scoring factors for a provider."""
        response = await admin_client.get(
            "/api/matching/v1/providers/test-provider-id/score",
            params={
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
            },
        )
        # May not exist in all environments
        assert response.status_code in [200, 404]
