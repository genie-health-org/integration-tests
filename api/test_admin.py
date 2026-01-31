"""Admin service API tests.

Tests for the Admin service which provides:
- Debug endpoints (7-point provider validation)
- Demo data generation
- Dashboard statistics
- Verification management
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import (
    assert_success_response,
    assert_error_response,
    assert_json_structure,
)
from config.test_accounts import DEFAULT_TEST_LOCATION


class TestAdminHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check_requires_auth(self, anon_client: APIClient):
        """Debug health endpoint requires authentication."""
        response = await anon_client.get("/api/admin/v1/debug/health")
        # Should return 401 for unauthenticated request
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_health_check_authenticated(self, admin_client: APIClient):
        """Debug health endpoint works with admin auth."""
        response = await admin_client.get("/api/admin/v1/debug/health")
        assert response.status_code == 200
        data = response.json()
        # Should have status information
        assert "redis" in data or "status" in data or "keycloak" in data


class TestAdminDebugHealth:
    """Debug health status endpoint tests."""

    @pytest.mark.asyncio
    async def test_debug_health_requires_auth(self, anon_client: APIClient):
        """Debug health should require admin authentication."""
        response = await anon_client.get("/api/admin/v1/debug/health")
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_debug_health_status(self, admin_client: APIClient):
        """Debug health should return system component status."""
        response = await admin_client.get("/api/admin/v1/debug/health")
        data = assert_success_response(response)

        # Should have status for major components
        assert "redis" in data or "status" in data
        assert "keycloak" in data or "status" in data
        assert "database" in data or "status" in data


class TestAdminDebugProviders:
    """Provider debug endpoint tests (7-point validation)."""

    @pytest.mark.asyncio
    async def test_provider_debug_status(self, admin_client: APIClient):
        """Should get comprehensive provider status with 7-point validation."""
        response = await admin_client.get(
            "/api/admin/v1/debug/providers/health.doctor/status",
            params={
                "test_lat": DEFAULT_TEST_LOCATION["latitude"],
                "test_lng": DEFAULT_TEST_LOCATION["longitude"],
            },
        )

        # May be 200 if provider exists, 404 if not
        if response.status_code == 200:
            data = response.json()

            # Verify 7-point check structure
            expected_checks = [
                "keycloak_exists",  # 1. Keycloak check
                "db_exists",  # 2. PostgreSQL check
                "h3_indexed",  # 3. Redis H3 index check
                # 4. Redis cache check (may be cache_profile)
                # 5. Online status (is_online)
                # 6. Match test (can_be_matched)
            ]

            for check in expected_checks:
                assert check in data, f"Missing check: {check}"

    @pytest.mark.asyncio
    async def test_provider_search(self, admin_client: APIClient):
        """Should be able to search providers across systems."""
        response = await admin_client.get(
            "/api/admin/v1/debug/providers/search",
            params={"query": "doctor"},
        )
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_all_test_providers_status(self, admin_client: APIClient):
        """Should get status summary for all test providers."""
        response = await admin_client.get("/api/admin/v1/debug/providers/status")
        assert response.status_code == 200


class TestAdminDebugH3:
    """H3 geospatial debug endpoint tests."""

    @pytest.mark.asyncio
    async def test_h3_search(self, admin_client: APIClient):
        """Should find providers from location using H3 index."""
        response = await admin_client.get(
            "/api/admin/v1/debug/h3/search",
            params={
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
                "service_type": "doctor",
                "radius_km": 10.0,
            },
        )
        data = assert_success_response(response)

        # Should have search metadata
        assert "h3_cell" in data or "search_location" in data
        assert "providers_found" in data or "providers" in data

    @pytest.mark.asyncio
    async def test_h3_cell_inspection(self, admin_client: APIClient):
        """Should be able to inspect providers in a specific H3 cell."""
        # Use H3 cell for test location (Overland Park, KS) at resolution 9
        # Generated with: h3.latlng_to_cell(38.8751, -94.6636, 9)
        response = await admin_client.get("/api/admin/v1/debug/h3/cell/8926566231bffff")
        # May return 200 with data or 404 if cell not indexed
        assert response.status_code in [200, 404]


class TestAdminDemo:
    """Demo data generation endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_demo_scenarios(self, admin_client: APIClient):
        """Should list available demo scenarios."""
        response = await admin_client.get("/api/admin/v1/demo/scenarios")
        data = assert_success_response(response)

        # Should be a list of scenarios
        assert isinstance(data, list) or "scenarios" in data

    @pytest.mark.asyncio
    async def test_get_demo_data_summary(self, admin_client: APIClient):
        """Should get summary of existing demo data."""
        response = await admin_client.get("/api/admin/v1/demo/data")
        data = assert_success_response(response)
        assert "total_providers" in data or "providers" in data

    @pytest.mark.asyncio
    async def test_geocode_address(self, admin_client: APIClient):
        """Should geocode an address to coordinates."""
        response = await admin_client.get(
            "/api/admin/v1/demo/geocode",
            params={"address": "Kansas City, Missouri, USA"},
        )
        data = assert_success_response(response)
        assert "latitude" in data or "lat" in data
        assert "longitude" in data or "lng" in data

    @pytest.mark.asyncio
    async def test_reverse_geocode(self, admin_client: APIClient):
        """Should reverse geocode coordinates to address."""
        response = await admin_client.get(
            "/api/admin/v1/demo/reverse-geocode",
            params={
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
            },
        )
        data = assert_success_response(response)
        assert "address" in data or "display_name" in data

    @pytest.mark.asyncio
    async def test_generate_providers(self, admin_client: APIClient):
        """Should generate demo providers at a location."""
        response = await admin_client.post(
            "/api/admin/v1/demo/providers/generate",
            json_data={
                "location": {
                    "latitude": DEFAULT_TEST_LOCATION["latitude"],
                    "longitude": DEFAULT_TEST_LOCATION["longitude"],
                },
                "service_types": ["plumber", "electrician"],
                "count": 2,
                "radius_km": 5.0,
                "scenario_id": "test_api",
            },
        )
        data = assert_success_response(response)

        assert "providers" in data or "providers_created" in data

        # Cleanup after test
        await admin_client.delete(
            "/api/admin/v1/demo/data",
            params={"scenario_id": "test_api"},
        )

    @pytest.mark.asyncio
    async def test_test_match(self, admin_client: APIClient):
        """Should test provider matching from a location."""
        response = await admin_client.get(
            "/api/admin/v1/demo/test-match",
            params={
                "latitude": DEFAULT_TEST_LOCATION["latitude"],
                "longitude": DEFAULT_TEST_LOCATION["longitude"],
                "service_type": "doctor",
                "limit": 5,
            },
        )
        # 200 with matches or 404 if no providers in area
        assert response.status_code in [200, 404]


class TestAdminDashboard:
    """Dashboard statistics endpoint tests."""

    @pytest.mark.asyncio
    async def test_dashboard_stats(self, admin_client: APIClient):
        """Should get dashboard statistics."""
        response = await admin_client.get("/api/admin/v1/dashboard/stats")
        data = assert_success_response(response)


class TestAdminVerifications:
    """Verification management endpoint tests."""

    @pytest.mark.asyncio
    async def test_list_pending_verifications(self, admin_client: APIClient):
        """Should list pending verification requests."""
        response = await admin_client.get("/api/admin/v1/verifications/pending")
        data = assert_success_response(response)
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_verification_by_id(self, admin_client: APIClient):
        """Should get a specific verification request."""
        response = await admin_client.get("/api/admin/v1/verifications/test-id")
        # 404 expected for non-existent ID
        assert response.status_code in [200, 404]
