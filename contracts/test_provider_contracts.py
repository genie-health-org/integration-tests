"""Contract tests for Provider Service.

These tests verify that frontend API calls to the Provider service
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_provider_contracts.py -v

Frontend service references:
    - libs/core/src/lib/services/provider-profile.service.ts
    - libs/core/src/lib/services/provider-location.service.ts
"""
import pytest
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestProviderProfileEndpoints:
    """Contract tests for Provider Profile endpoints."""

    @pytest.mark.asyncio
    async def test_get_profile_returns_200_auto_creates(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/provider/v1/profile/{provider_id}

        Frontend: ProviderProfileService.getProfile(providerId)
        Backend: Auto-creates profile if doesn't exist
        Expected: 200 with ProviderProfileResponse
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/provider/v1/profile/{provider_id}"
        )

        assert response.status_code == 200, (
            f"Expected 200 (profile auto-creates), got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "provider_id" in data, "Response missing 'provider_id' field"
        assert "language" in data, "Response missing 'language' field"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/profile/{provider_id}",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderProfileResponse",
        )

    @pytest.mark.asyncio
    async def test_put_profile_updates_successfully(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        PUT /api/provider/v1/profile/{provider_id}

        Frontend: ProviderProfileService.updateProfile(providerId, data)
        Expected: 200 with updated profile
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        update_data = {
            "language": "en",
            "display_name": "Test Provider",
            "specialty": "General Medicine",
        }

        response = await provider_health_client.put(
            f"/api/provider/v1/profile/{provider_id}",
            json_data=update_data,
        )

        assert response.status_code == 200, (
            f"Expected 200 for profile update, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "provider_id" in data, "Response missing 'provider_id'"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/profile/{provider_id}",
            method="PUT",
            request_body=update_data,
            response_status=200,
            response_body=data,
            schema_name="ProviderProfileResponse",
        )


class TestProviderOnboardingEndpoints:
    """Contract tests for Provider Onboarding endpoints."""

    @pytest.mark.asyncio
    async def test_get_onboarding_status(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/provider/v1/profile/{provider_id}/onboarding

        Frontend: ProviderProfileService.getOnboardingStatus(providerId)
        Expected: 200 with ProviderOnboardingStatusResponse
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/provider/v1/profile/{provider_id}/onboarding"
        )

        assert response.status_code == 200, (
            f"Expected 200 for onboarding status, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "onboarding_completed" in data, "Response missing 'onboarding_completed'"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/profile/{provider_id}/onboarding",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderOnboardingStatusResponse",
        )

    @pytest.mark.asyncio
    async def test_patch_onboarding_status(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        PATCH /api/provider/v1/profile/{provider_id}/onboarding

        Frontend: ProviderProfileService.updateOnboardingStatus(providerId, data)
        Expected: 200 with updated onboarding status
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        update_data = {
            "has_seen_verification_intro": True,
        }

        response = await provider_health_client.patch(
            f"/api/provider/v1/profile/{provider_id}/onboarding",
            json_data=update_data,
        )

        assert response.status_code == 200, (
            f"Expected 200 for onboarding update, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "onboarding_completed" in data, "Response missing 'onboarding_completed'"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/profile/{provider_id}/onboarding",
            method="PATCH",
            request_body=update_data,
            response_status=200,
            response_body=data,
            schema_name="ProviderOnboardingStatusResponse",
        )


class TestProviderRecordEndpoints:
    """Contract tests for Provider record (business data) endpoints."""

    @pytest.mark.asyncio
    async def test_get_provider_returns_200_auto_creates(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/provider/v1/providers/{provider_id}

        Frontend: ProviderService.getProvider(providerId)
        Backend: Auto-creates provider record with defaults
        Expected: 200 with ProviderResponse
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/provider/v1/providers/{provider_id}"
        )

        assert response.status_code == 200, (
            f"Expected 200 (provider auto-creates), got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "id" in data or "keycloak_id" in data, "Response missing provider identifier"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/providers/{provider_id}",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderResponse",
        )


class TestProviderServiceTypesEndpoints:
    """Contract tests for Provider Service Types endpoints."""

    @pytest.mark.asyncio
    async def test_get_service_types(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/provider/v1/providers/{provider_id}/service-types

        Frontend: ProviderService.getServiceTypes(providerId)
        Expected: 200 with ProviderServiceTypesResponse
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/provider/v1/providers/{provider_id}/service-types"
        )

        assert response.status_code == 200, (
            f"Expected 200 for service types, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "provider_id" in data, "Response missing 'provider_id'"
        assert "service_types" in data, "Response missing 'service_types' list"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/providers/{provider_id}/service-types",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderServiceTypesResponse",
        )

    @pytest.mark.asyncio
    async def test_add_service_type(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/provider/v1/providers/{provider_id}/service-types

        Frontend: ProviderService.addServiceType(providerId, serviceType)
        Expected: 200 with updated service types list

        Note: May return 409 if service type already exists
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        add_data = {
            "service_category": "health",
            "service_type": "general_practitioner",
        }

        response = await provider_health_client.post(
            f"/api/provider/v1/providers/{provider_id}/service-types",
            json_data=add_data,
        )

        # Accept 200 (added) or 409 (already exists)
        assert response.status_code in [200, 409], (
            f"Expected 200 or 409, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/providers/{provider_id}/service-types",
            method="POST",
            request_body=add_data,
            response_status=response.status_code,
            response_body=data,
            schema_name="ProviderServiceTypesResponse",
        )


class TestProviderLocationEndpoints:
    """Contract tests for Provider Location endpoints."""

    @pytest.mark.asyncio
    async def test_get_location(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/provider/v1/providers/{provider_id}/location

        Frontend: ProviderLocationService.getLocation(providerId)
        Expected: 200 with LocationResponse, or 404 if not set
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/provider/v1/providers/{provider_id}/location"
        )

        # Location may not be set yet - accept 200 or 404
        assert response.status_code in [200, 404], (
            f"Expected 200 or 404, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/providers/{provider_id}/location",
            method="GET",
            request_body=None,
            response_status=response.status_code,
            response_body=data,
            schema_name="LocationResponse" if response.status_code == 200 else None,
        )

    @pytest.mark.asyncio
    async def test_put_location(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        PUT /api/provider/v1/providers/{provider_id}/location

        Frontend: ProviderLocationService.updateLocation(providerId, location)
        Expected: 200 with updated LocationResponse
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        # Use Kansas City test location
        location_data = {
            "latitude": 38.8751,
            "longitude": -94.6636,
            "address": "Overland Park, KS",
            "service_radius_km": 15.0,
        }

        response = await provider_health_client.put(
            f"/api/provider/v1/providers/{provider_id}/location",
            json_data=location_data,
        )

        assert response.status_code == 200, (
            f"Expected 200 for location update, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert "latitude" in data, "Response missing 'latitude'"
        assert "longitude" in data, "Response missing 'longitude'"

        contract_logger.log_contract(
            service="provider",
            endpoint=f"/providers/{provider_id}/location",
            method="PUT",
            request_body=location_data,
            response_status=200,
            response_body=data,
            schema_name="LocationResponse",
        )
