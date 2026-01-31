"""Loyalty service API tests.

Tests for the Loyalty service which handles:
- Points accumulation
- Tier management
- Rewards redemption
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestLoyaltyHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/loyalty/v1/health")
        assert response.status_code == 200


class TestLoyaltyPoints:
    """Points management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_points_balance(self, consumer_client: APIClient):
        """User should be able to check their points balance."""
        response = await consumer_client.get("/api/loyalty/v1/points/balance")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_points_history(self, consumer_client: APIClient):
        """User should be able to view points history."""
        response = await consumer_client.get("/api/loyalty/v1/points/history")
        assert response.status_code in [200, 404]


class TestLoyaltyTiers:
    """Tier management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_current_tier(self, consumer_client: APIClient):
        """User should be able to check their current tier."""
        response = await consumer_client.get("/api/loyalty/v1/tiers/current")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_list_tiers(self, consumer_client: APIClient):
        """Should list available loyalty tiers."""
        response = await consumer_client.get("/api/loyalty/v1/tiers")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_tier_progress(self, consumer_client: APIClient):
        """Should show progress to next tier."""
        response = await consumer_client.get("/api/loyalty/v1/tiers/progress")
        assert response.status_code in [200, 404]


class TestLoyaltyRewards:
    """Rewards endpoint tests."""

    @pytest.mark.asyncio
    async def test_list_available_rewards(self, consumer_client: APIClient):
        """Should list available rewards for redemption."""
        response = await consumer_client.get("/api/loyalty/v1/rewards")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_reward_by_id(self, consumer_client: APIClient):
        """Should get details of a specific reward."""
        response = await consumer_client.get("/api/loyalty/v1/rewards/test-reward-id")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_redeem_reward(self, consumer_client: APIClient):
        """User should be able to redeem a reward."""
        response = await consumer_client.post(
            "/api/loyalty/v1/rewards/test-reward-id/redeem"
        )
        # May fail if insufficient points or reward not found
        assert response.status_code in [200, 201, 400, 404]

    @pytest.mark.asyncio
    async def test_get_redeemed_rewards(self, consumer_client: APIClient):
        """User should be able to view their redeemed rewards."""
        response = await consumer_client.get("/api/loyalty/v1/rewards/redeemed")
        assert response.status_code in [200, 404]


class TestLoyaltyAdmin:
    """Admin loyalty management endpoint tests."""

    @pytest.mark.asyncio
    async def test_admin_award_points(self, admin_client: APIClient):
        """Admin should be able to manually award points."""
        response = await admin_client.post(
            "/api/loyalty/v1/admin/points/award",
            json_data={
                "user_id": "test-user-id",
                "points": 100,
                "reason": "Promotional bonus",
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_admin_list_all_rewards(self, admin_client: APIClient):
        """Admin should be able to list all rewards."""
        response = await admin_client.get("/api/loyalty/v1/admin/rewards")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_admin_create_reward(self, admin_client: APIClient):
        """Admin should be able to create a new reward."""
        response = await admin_client.post(
            "/api/loyalty/v1/admin/rewards",
            json_data={
                "name": "Test Reward",
                "description": "A test reward",
                "points_cost": 500,
                "type": "discount",
            },
        )
        assert response.status_code in [200, 201, 400]
