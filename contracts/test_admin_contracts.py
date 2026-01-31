"""Contract tests for Admin Service.

These tests verify that frontend API calls to the Admin service
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_admin_contracts.py -v

Frontend service references:
    - apps/admin/src/app/core/services/admin-api.service.ts
"""
import pytest
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestAdminDashboardEndpoints:
    """Contract tests for Admin Dashboard endpoints."""

    @pytest.mark.asyncio
    async def test_get_dashboard_stats(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/dashboard/stats

        Frontend: AdminApiService.getDashboardStats()
        Expected: 200 with DashboardStats object
        """
        response = await admin_client.get("/api/admin/v1/dashboard/stats")

        assert response.status_code == 200, (
            f"Expected 200 for dashboard stats, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Verify expected fields exist
        expected_fields = ["total_users", "total_providers", "pending_verifications", "active_requests"]
        for field in expected_fields:
            assert field in data, f"Response missing '{field}' field"

        contract_logger.log_contract(
            service="admin",
            endpoint="/dashboard/stats",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="DashboardStats",
        )


class TestAdminDebugEndpoints:
    """Contract tests for Admin Debug Dashboard endpoints."""

    @pytest.mark.asyncio
    async def test_debug_health_check(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/debug/health

        Frontend: AdminApiService.getDebugHealth()
        Expected: 200 with health status of backend services
        """
        response = await admin_client.get("/api/admin/v1/debug/health")

        assert response.status_code == 200, (
            f"Expected 200 for debug health, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Verify health status fields
        assert "redis" in data or "database" in data or "keycloak" in data, (
            "Response should contain health status for at least one service"
        )

        contract_logger.log_contract(
            service="admin",
            endpoint="/debug/health",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="DebugHealthStatus",
        )

    @pytest.mark.asyncio
    async def test_get_all_providers_status(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/debug/providers/status

        Frontend: AdminApiService.getAllProvidersStatus()
        Expected: 200 with list of provider status summaries
        """
        response = await admin_client.get("/api/admin/v1/debug/providers/status")

        assert response.status_code == 200, (
            f"Expected 200 for providers status, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list
        assert isinstance(data, list), "Response should be a list of provider summaries"

        contract_logger.log_contract(
            service="admin",
            endpoint="/debug/providers/status",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderDebugSummary[]",
        )


class TestAdminVerificationEndpoints:
    """Contract tests for Admin Verification endpoints."""

    @pytest.mark.asyncio
    async def test_get_pending_verifications(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/verifications/pending

        Frontend: AdminApiService.getPendingVerifications()
        Expected: 200 with list of providers pending verification
        """
        response = await admin_client.get("/api/admin/v1/verifications/pending")

        assert response.status_code == 200, (
            f"Expected 200 for pending verifications, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list
        assert isinstance(data, list), "Response should be a list of providers"

        contract_logger.log_contract(
            service="admin",
            endpoint="/verifications/pending",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="Provider[]",
        )


class TestAdminDemoEndpoints:
    """Contract tests for Admin Demo Generator endpoints."""

    @pytest.mark.asyncio
    async def test_get_demo_scenarios(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/demo/scenarios

        Frontend: AdminApiService.getDemoScenarios()
        Expected: 200 with list of available demo scenarios
        """
        response = await admin_client.get("/api/admin/v1/demo/scenarios")

        assert response.status_code == 200, (
            f"Expected 200 for demo scenarios, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list
        assert isinstance(data, list), "Response should be a list of scenarios"

        contract_logger.log_contract(
            service="admin",
            endpoint="/demo/scenarios",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="DemoScenario[]",
        )

    @pytest.mark.asyncio
    async def test_geocode_address(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/demo/geocode?address={address}

        Frontend: AdminApiService.geocodeAddress(address)
        Expected: 200 with geocoding result
        """
        test_address = "Overland Park, KS"
        response = await admin_client.get(
            f"/api/admin/v1/demo/geocode?address={test_address}"
        )

        assert response.status_code == 200, (
            f"Expected 200 for geocoding, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "latitude" in data, "Response missing 'latitude' field"
        assert "longitude" in data, "Response missing 'longitude' field"

        contract_logger.log_contract(
            service="admin",
            endpoint="/demo/geocode",
            method="GET",
            request_body={"address": test_address},
            response_status=200,
            response_body=data,
            schema_name="GeocodingResult",
        )


class TestAdminH3Endpoints:
    """Contract tests for Admin H3 geolocation endpoints."""

    @pytest.mark.asyncio
    async def test_h3_search(
        self, admin_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/admin/v1/debug/h3/search?latitude={lat}&longitude={lng}&service_type={type}

        Frontend: AdminApiService.searchH3Location(lat, lng, serviceType)
        Expected: 200 with location search results
        """
        # Use Kansas City test location
        params = {
            "latitude": 38.8751,
            "longitude": -94.6636,
            "service_type": "general_practitioner",
            "radius_km": 15,
        }
        response = await admin_client.get(
            f"/api/admin/v1/debug/h3/search?latitude={params['latitude']}&longitude={params['longitude']}&service_type={params['service_type']}&radius_km={params['radius_km']}"
        )

        assert response.status_code == 200, (
            f"Expected 200 for H3 search, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "search_location" in data or "h3_cell" in data or "providers_found" in data, (
            "Response should contain search result fields"
        )

        contract_logger.log_contract(
            service="admin",
            endpoint="/debug/h3/search",
            method="GET",
            request_body=params,
            response_status=200,
            response_body=data,
            schema_name="LocationSearchResult",
        )
