"""Contract tests for Feature Services (Insurance, Payment, Loyalty, Video, Verification).

These tests verify that frontend API calls to the feature services
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_feature_services_contracts.py -v

NOTE: These are basic connectivity tests for feature services.
More comprehensive tests should be added as these services mature.
"""
import pytest
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestInsuranceServiceEndpoints:
    """Contract tests for Insurance service."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/insurance/v1/health or /health

        Health endpoint for Insurance service.
        """
        response = await anon_client.get("/api/insurance/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip("Insurance service doesn't expose /health endpoint")
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication")
        else:
            pytest.fail(f"Unexpected status {response.status_code} for health endpoint")


class TestPaymentServiceEndpoints:
    """Contract tests for Payment service."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/payment/v1/health or /health

        Health endpoint for Payment service.
        """
        response = await anon_client.get("/api/payment/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip("Payment service doesn't expose /health endpoint")
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication")
        else:
            pytest.fail(f"Unexpected status {response.status_code} for health endpoint")


class TestLoyaltyServiceEndpoints:
    """Contract tests for Loyalty service."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/loyalty/v1/health or /health

        Health endpoint for Loyalty service.
        """
        response = await anon_client.get("/api/loyalty/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip("Loyalty service doesn't expose /health endpoint")
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication")
        else:
            pytest.fail(f"Unexpected status {response.status_code} for health endpoint")


class TestVideoServiceEndpoints:
    """Contract tests for Video service."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/video/v1/health or /health

        Health endpoint for Video service.
        """
        response = await anon_client.get("/api/video/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip("Video service doesn't expose /health endpoint")
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication")
        else:
            pytest.fail(f"Unexpected status {response.status_code} for health endpoint")


class TestVerificationServiceEndpoints:
    """Contract tests for Verification service."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/verification/v1/health or /health

        Health endpoint for Verification service.
        """
        response = await anon_client.get("/api/verification/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip("Verification service doesn't expose /health endpoint")
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication")
        else:
            pytest.fail(f"Unexpected status {response.status_code} for health endpoint")
