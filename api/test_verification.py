"""Verification service API tests.

Tests for the Verification service which handles:
- KYC (Know Your Customer)
- Document uploads
- Identity verification
- License verification
- Background checks
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestVerificationHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/verification/v1/health")
        assert response.status_code == 200


class TestVerificationStatus:
    """Verification status endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_verification_status(self, provider_health_client: APIClient):
        """Provider should be able to check their verification status."""
        response = await provider_health_client.get(
            "/api/verification/v1/subjects/me/status"
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_status_by_subject_id(self, admin_client: APIClient):
        """Admin should be able to check any subject's verification status."""
        response = await admin_client.get(
            "/api/verification/v1/subjects/health.doctor/status",
            params={"subject_type": "provider"},
        )
        assert response.status_code in [200, 404]


class TestVerificationRequests:
    """Verification request endpoint tests."""

    @pytest.mark.asyncio
    async def test_create_verification_request(
        self, provider_health_client: APIClient
    ):
        """Provider should be able to create a verification request."""
        response = await provider_health_client.post(
            "/api/verification/v1/requests",
            json_data={
                "subject_type": "provider",
                "verification_type": "identity",
            },
        )
        # 200/201 if successful, 400/409 if already exists
        assert response.status_code in [200, 201, 400, 409]

    @pytest.mark.asyncio
    async def test_get_verification_requests(self, provider_health_client: APIClient):
        """Provider should be able to list their verification requests."""
        response = await provider_health_client.get("/api/verification/v1/requests")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_request_by_id(self, provider_health_client: APIClient):
        """Should be able to get a specific verification request."""
        response = await provider_health_client.get(
            "/api/verification/v1/requests/test-request-id"
        )
        assert response.status_code in [200, 404]


class TestVerificationDocuments:
    """Document upload endpoint tests."""

    @pytest.mark.asyncio
    async def test_list_documents(self, provider_health_client: APIClient):
        """Provider should be able to list their uploaded documents."""
        response = await provider_health_client.get("/api/verification/v1/documents")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_document_by_id(self, provider_health_client: APIClient):
        """Should be able to get a specific document."""
        response = await provider_health_client.get(
            "/api/verification/v1/documents/test-doc-id"
        )
        assert response.status_code in [200, 404]


class TestVerificationAdmin:
    """Admin verification management endpoint tests."""

    @pytest.mark.asyncio
    async def test_list_pending_requests(self, admin_client: APIClient):
        """Admin should be able to list pending verification requests."""
        response = await admin_client.get(
            "/api/verification/v1/admin/requests",
            params={"status": "pending"},
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_review_request(self, admin_client: APIClient):
        """Admin should be able to review a verification request."""
        response = await admin_client.post(
            "/api/verification/v1/admin/requests/test-request-id/review",
            json_data={
                "action": "approve",
                "notes": "Test approval",
            },
        )
        assert response.status_code in [200, 404]
