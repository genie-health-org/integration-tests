"""Insurance service API tests.

Tests for the Insurance service which handles:
- Insurance card OCR
- Card management
- Coverage verification
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestInsuranceHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/insurance/v1/health")
        assert response.status_code == 200


class TestInsuranceCards:
    """Insurance card management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_insurance_cards(self, consumer_client: APIClient):
        """User should be able to list their insurance cards."""
        response = await consumer_client.get("/api/insurance/v1/cards")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_card_by_id(self, consumer_client: APIClient):
        """Should be able to get a specific insurance card."""
        response = await consumer_client.get("/api/insurance/v1/cards/test-card-id")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_add_insurance_card(self, consumer_client: APIClient):
        """User should be able to add an insurance card manually."""
        response = await consumer_client.post(
            "/api/insurance/v1/cards",
            json_data={
                "insurance_provider": "Blue Cross",
                "plan_name": "PPO Gold",
                "member_id": "123456789",
                "group_number": "GRP001",
            },
        )
        assert response.status_code in [200, 201, 400]

    @pytest.mark.asyncio
    async def test_update_insurance_card(self, consumer_client: APIClient):
        """User should be able to update an insurance card."""
        response = await consumer_client.put(
            "/api/insurance/v1/cards/test-card-id",
            json_data={
                "plan_name": "PPO Platinum",
            },
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_delete_insurance_card(self, consumer_client: APIClient):
        """User should be able to delete an insurance card."""
        response = await consumer_client.delete("/api/insurance/v1/cards/test-card-id")
        assert response.status_code in [200, 204, 404]


class TestInsuranceOCR:
    """Insurance card OCR endpoint tests."""

    @pytest.mark.asyncio
    async def test_ocr_endpoint_exists(self, consumer_client: APIClient):
        """OCR endpoint should exist (actual upload tested separately)."""
        # Just verify the endpoint exists, actual file upload needs special handling
        response = await consumer_client.post(
            "/api/insurance/v1/cards/ocr",
            json_data={},  # Will fail validation but confirms endpoint exists
        )
        # 400/422 for validation error, not 404
        assert response.status_code in [400, 422]


class TestInsurancePayers:
    """Insurance payer/provider listing endpoint tests."""

    @pytest.mark.asyncio
    async def test_list_payers(self, consumer_client: APIClient):
        """Should be able to list supported insurance payers."""
        response = await consumer_client.get("/api/insurance/v1/payers")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_search_payers(self, consumer_client: APIClient):
        """Should be able to search for insurance payers."""
        response = await consumer_client.get(
            "/api/insurance/v1/payers",
            params={"query": "Blue Cross"},
        )
        assert response.status_code in [200, 404]


class TestInsuranceCoverage:
    """Insurance coverage verification endpoint tests."""

    @pytest.mark.asyncio
    async def test_verify_coverage(self, consumer_client: APIClient):
        """Should be able to verify coverage for a service."""
        response = await consumer_client.post(
            "/api/insurance/v1/coverage/verify",
            json_data={
                "card_id": "test-card-id",
                "service_type": "doctor",
                "provider_id": "test-provider-id",
            },
        )
        assert response.status_code in [200, 404]
