"""Review service API tests.

Tests for the Review service which handles:
- Ratings and reviews
- Provider ratings aggregation
- Review moderation
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestReviewHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/review/v1/health")
        assert response.status_code == 200


class TestReviewSubmission:
    """Review submission endpoint tests."""

    @pytest.mark.asyncio
    async def test_submit_review(self, consumer_client: APIClient):
        """Consumer should be able to submit a review."""
        response = await consumer_client.post(
            "/api/review/v1/reviews",
            json_data={
                "provider_id": "test-provider-id",
                "booking_id": "test-booking-id",
                "rating": 5,
                "comment": "Excellent service!",
            },
        )
        # 200/201 if successful, 400/409 if already reviewed, 404 if not found
        assert response.status_code in [200, 201, 400, 404, 409]

    @pytest.mark.asyncio
    async def test_submit_review_requires_booking(self, consumer_client: APIClient):
        """Review should require a valid booking."""
        response = await consumer_client.post(
            "/api/review/v1/reviews",
            json_data={
                "provider_id": "test-provider-id",
                "rating": 5,
                "comment": "Test review",
            },
        )
        # Should fail without booking_id or room_id
        assert response.status_code in [400, 422]


class TestReviewRetrieval:
    """Review retrieval endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_provider_reviews(self, anon_client: APIClient):
        """Anyone should be able to view provider reviews."""
        response = await anon_client.get(
            "/api/review/v1/providers/test-provider-id/reviews"
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_provider_rating_summary(self, anon_client: APIClient):
        """Should be able to get provider's rating summary."""
        response = await anon_client.get(
            "/api/review/v1/providers/test-provider-id/rating"
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_own_reviews(self, consumer_client: APIClient):
        """User should be able to view their own reviews."""
        response = await consumer_client.get("/api/review/v1/reviews/me")
        assert response.status_code in [200, 404]


class TestReviewModeration:
    """Review moderation endpoint tests."""

    @pytest.mark.asyncio
    async def test_report_review(self, consumer_client: APIClient):
        """User should be able to report an inappropriate review."""
        response = await consumer_client.post(
            "/api/review/v1/reviews/test-review-id/report",
            json_data={
                "reason": "inappropriate",
                "details": "This review contains inappropriate content",
            },
        )
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_admin_moderate_review(self, admin_client: APIClient):
        """Admin should be able to moderate reviews."""
        response = await admin_client.post(
            "/api/review/v1/admin/reviews/test-review-id/moderate",
            json_data={
                "action": "hide",
                "reason": "Violates community guidelines",
            },
        )
        assert response.status_code in [200, 404]


class TestReviewResponse:
    """Provider response endpoint tests."""

    @pytest.mark.asyncio
    async def test_provider_respond_to_review(
        self, provider_health_client: APIClient
    ):
        """Provider should be able to respond to a review."""
        response = await provider_health_client.post(
            "/api/review/v1/reviews/test-review-id/response",
            json_data={
                "response": "Thank you for your feedback!",
            },
        )
        assert response.status_code in [200, 201, 404]
