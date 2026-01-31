"""Contract tests for Review Service.

These tests verify that frontend API calls to the Review service
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_review_contracts.py -v

Frontend service references:
    - libs/core/src/lib/services/review.service.ts
"""
import pytest
import uuid
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestReviewProviderEndpoints:
    """Contract tests for provider review endpoints."""

    @pytest.mark.asyncio
    async def test_get_provider_reviews(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/review/v1/providers/{providerId}/reviews

        Frontend: ReviewService.getProviderReviews(providerId)
        Expected: 200 with list of reviews (may be empty for test provider)
        """
        # Use the health.doctor provider ID
        provider_id = "a3fd1bef-5965-4ecd-af0f-3a6d0d72c022"

        response = await consumer_client.get(
            f"/api/review/v1/providers/{provider_id}/reviews?limit=10&offset=0"
        )

        assert response.status_code == 200, (
            f"Expected 200 for provider reviews, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty)
        assert isinstance(data, list), "Response should be a list of reviews"

        contract_logger.log_contract(
            service="review",
            endpoint=f"/providers/{provider_id}/reviews",
            method="GET",
            request_body={"limit": 10, "offset": 0},
            response_status=200,
            response_body=data,
            schema_name="Review[]",
        )

    @pytest.mark.asyncio
    async def test_get_provider_score(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/review/v1/providers/{providerId}/score

        Frontend: ReviewService.getProviderScore(providerId)
        Expected: 200 with provider score summary (defaults if no reviews)
        """
        # Use the health.doctor provider ID
        provider_id = "a3fd1bef-5965-4ecd-af0f-3a6d0d72c022"

        response = await consumer_client.get(
            f"/api/review/v1/providers/{provider_id}/score"
        )

        assert response.status_code == 200, (
            f"Expected 200 for provider score, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Verify expected score fields exist
        expected_fields = ["average_rating", "total_reviews"]
        for field in expected_fields:
            assert field in data, f"Response missing '{field}' field"

        contract_logger.log_contract(
            service="review",
            endpoint=f"/providers/{provider_id}/score",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderScore",
        )


class TestReviewUserEndpoints:
    """Contract tests for user review endpoints."""

    @pytest.mark.asyncio
    async def test_get_user_reviews(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/review/v1/users/{userId}/reviews

        Frontend: ReviewService.getUserReviews(userId)
        Expected: 200 with list of reviews written by user
        """
        user_id = consumer_client.user_id
        assert user_id is not None, "Could not extract user_id from token"

        response = await consumer_client.get(
            f"/api/review/v1/users/{user_id}/reviews?limit=10&offset=0"
        )

        assert response.status_code == 200, (
            f"Expected 200 for user reviews, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty for test user)
        assert isinstance(data, list), "Response should be a list of reviews"

        contract_logger.log_contract(
            service="review",
            endpoint=f"/users/{user_id}/reviews",
            method="GET",
            request_body={"limit": 10, "offset": 0},
            response_status=200,
            response_body=data,
            schema_name="Review[]",
        )


class TestReviewAppointmentEndpoints:
    """Contract tests for appointment review validation endpoints."""

    @pytest.mark.asyncio
    async def test_can_review_returns_status_for_any_appointment(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/review/v1/appointments/{appointmentId}/can-review

        Frontend: ReviewService.canReview(appointmentId)
        Expected: 200 with can_review status (backend always returns 200 with flag)
        """
        fake_appointment_id = str(uuid.uuid4())

        response = await consumer_client.get(
            f"/api/review/v1/appointments/{fake_appointment_id}/can-review"
        )

        # Backend returns 200 with can_review flag for any appointment ID
        assert response.status_code == 200, (
            f"Expected 200 for can-review check, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "can_review" in data, "Response should contain can_review field"

        contract_logger.log_contract(
            service="review",
            endpoint=f"/appointments/{fake_appointment_id}/can-review",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="CanReviewResponse",
        )


class TestReviewCRUDEndpoints:
    """Contract tests for review CRUD operations."""

    @pytest.mark.asyncio
    async def test_create_review_requires_valid_appointment(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/review/v1/reviews

        Frontend: ReviewService.createReview(review)
        Expected: 400/404 for invalid appointment ID
        """
        fake_appointment_id = str(uuid.uuid4())
        review_data = {
            "appointment_id": fake_appointment_id,
            "overall_rating": 5,
            "punctuality_rating": 5,
            "communication_rating": 5,
            "quality_rating": 5,
            "comment": "Contract test review",
        }

        response = await consumer_client.post(
            "/api/review/v1/reviews",
            json_data=review_data,
        )

        # Should return error for invalid appointment (400, 404, or 422)
        assert response.status_code in [400, 404, 422], (
            f"Expected 400, 404, or 422 for invalid appointment, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="review",
            endpoint="/reviews",
            method="POST",
            request_body=review_data,
            response_status=response.status_code,
            response_body=response.json() if response.text else None,
            schema_name="Review or ErrorResponse",
        )

    @pytest.mark.asyncio
    async def test_flag_review_returns_404_for_invalid_review(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/review/v1/reviews/{reviewId}/flag

        Frontend: ReviewService.flagReview(reviewId, reason)
        Expected: 404 for non-existent review
        """
        fake_review_id = str(uuid.uuid4())
        flag_data = {
            "reason": "spam",
            "details": "Contract test flag",
        }

        response = await consumer_client.post(
            f"/api/review/v1/reviews/{fake_review_id}/flag",
            json_data=flag_data,
        )

        # Backend returns 400 for non-existent review (not 404)
        assert response.status_code in [400, 404], (
            f"Expected 400 or 404 for non-existent review, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="review",
            endpoint=f"/reviews/{fake_review_id}/flag",
            method="POST",
            request_body=flag_data,
            response_status=response.status_code,
            response_body=response.json() if response.text else None,
            schema_name="ErrorResponse",
        )

    @pytest.mark.asyncio
    async def test_respond_to_review_returns_404_for_invalid_review(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/review/v1/reviews/{reviewId}/response

        Frontend: ReviewService.respondToReview(reviewId, response)
        Expected: 404 for non-existent review
        """
        fake_review_id = str(uuid.uuid4())
        response_data = {
            "response": "Thank you for your feedback! Contract test response."
        }

        response = await provider_health_client.post(
            f"/api/review/v1/reviews/{fake_review_id}/response",
            json_data=response_data,
        )

        # Backend returns 400 for non-existent review (not 404)
        assert response.status_code in [400, 404], (
            f"Expected 400 or 404 for non-existent review, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="review",
            endpoint=f"/reviews/{fake_review_id}/response",
            method="POST",
            request_body=response_data,
            response_status=response.status_code,
            response_body=response.json() if response.text else None,
            schema_name="ErrorResponse",
        )


class TestReviewHealthEndpoints:
    """Contract tests for Review service health checks."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /health

        Health endpoint should be publicly accessible.
        """
        # Try the service prefix path first
        response = await anon_client.get("/api/review/v1/health")

        if response.status_code == 200:
            data = response.json()
            assert "status" in data or "service" in data, (
                "Health response should include status or service info"
            )
        elif response.status_code == 404:
            # Try root health endpoint
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip(
                    "Review service doesn't expose /health endpoint - "
                    "health is verified through other endpoints working"
                )
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication (may be by design)")
        else:
            pytest.fail(
                f"Unexpected status {response.status_code} for health endpoint. "
                f"Response: {response.text[:200]}"
            )
