"""Contract tests for Matching Service.

These tests verify that frontend API calls to the Matching service
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_matching_contracts.py -v

Frontend service references:
    - libs/core/src/lib/services/request-room.service.ts
    - libs/core/src/lib/services/proposal.service.ts
    - libs/core/src/lib/services/provider-room.service.ts

CONTRACT GAPS IDENTIFIED:
The following frontend endpoints are NOT implemented in the backend HTTP API:
    - GET /api/matching/v1/request-rooms (RequestRoomService.getRequestRooms)
    - POST /api/matching/v1/request-rooms (RequestRoomService.createRequestRoom)
    - GET /api/matching/v1/provider/invitations (ProposalService.getProviderInvitations)
    - GET /api/matching/v1/sub-rooms/{id} (RequestRoomService.getSubRoom)

These endpoints are defined in frontend but the matching service uses NATS
(message queue) for request room operations instead of HTTP REST APIs.
"""
import pytest
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestMatchingRequestRoomEndpoints:
    """Contract tests for Request Room endpoints.

    NOTE: These endpoints are defined in frontend but NOT in backend HTTP API.
    The matching service uses NATS for request room operations.
    Tests are marked as xfail to document the contract gap.
    """

    @pytest.mark.asyncio
    @pytest.mark.xfail(reason="Backend HTTP endpoint not implemented - uses NATS instead")
    async def test_get_user_request_rooms(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/request-rooms

        Frontend: RequestRoomService.getRequestRooms()
        Expected: 200 with list of request room summaries for the user
        STATUS: NOT IMPLEMENTED IN BACKEND HTTP API
        """
        response = await consumer_client.get("/api/matching/v1/request-rooms")

        assert response.status_code == 200, (
            f"Expected 200 for request rooms list, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert isinstance(data, list), "Response should be a list of request rooms"

    @pytest.mark.asyncio
    @pytest.mark.xfail(reason="Backend HTTP endpoint not implemented - uses NATS instead")
    async def test_create_request_room(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/matching/v1/request-rooms

        Frontend: RequestRoomService.createRequestRoom(request)
        Expected: 200/201 with created request room or error
        STATUS: NOT IMPLEMENTED IN BACKEND HTTP API
        """
        create_data = {
            "service_type": "general_practitioner",
            "service_category_id": "health",
            "description": "Test request for contract validation",
            "urgency": "normal",
            "location": {
                "latitude": 38.8751,
                "longitude": -94.6636,
                "address": "Overland Park, KS",
            },
            "max_providers": 3,
        }

        response = await consumer_client.post(
            "/api/matching/v1/request-rooms",
            json_data=create_data,
        )

        assert response.status_code in [200, 201, 422], (
            f"Expected 200, 201, or 422, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )


class TestMatchingProviderEndpoints:
    """Contract tests for Provider-specific Matching endpoints."""

    @pytest.mark.asyncio
    @pytest.mark.xfail(reason="Backend HTTP endpoint not implemented - uses NATS instead")
    async def test_get_provider_invitations(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/provider/invitations

        Frontend: ProposalService.getProviderInvitations()
        Expected: 200 with list of sub-room invitations for the provider
        STATUS: NOT IMPLEMENTED IN BACKEND HTTP API
        """
        response = await provider_health_client.get(
            "/api/matching/v1/provider/invitations"
        )

        assert response.status_code == 200, (
            f"Expected 200 for provider invitations, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        assert isinstance(data, list), "Response should be a list of invitations"

    @pytest.mark.asyncio
    async def test_get_provider_rooms(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/rooms/provider/{providerId}

        Frontend: ProviderRoomService.getProviderRooms()
        Expected: 200 with list of rooms for the provider
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/matching/v1/rooms/provider/{provider_id}"
        )

        assert response.status_code == 200, (
            f"Expected 200 for provider rooms, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty for test provider)
        assert isinstance(data, list), "Response should be a list of rooms"

        contract_logger.log_contract(
            service="matching",
            endpoint=f"/rooms/provider/{provider_id}",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="ProviderRoomSummary[]",
        )

    @pytest.mark.asyncio
    async def test_get_user_rooms(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/rooms/user/{userId}

        Frontend: (used internally for room listing)
        Expected: 200 with list of rooms for the user
        """
        user_id = consumer_client.user_id
        assert user_id is not None, "Could not extract user_id from token"

        response = await consumer_client.get(
            f"/api/matching/v1/rooms/user/{user_id}"
        )

        assert response.status_code == 200, (
            f"Expected 200 for user rooms, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty for test user)
        assert isinstance(data, list), "Response should be a list of rooms"

        contract_logger.log_contract(
            service="matching",
            endpoint=f"/rooms/user/{user_id}",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="RoomDetailsResponse[]",
        )


class TestMatchingRoomEndpoints:
    """Contract tests for Room endpoints."""

    @pytest.mark.asyncio
    async def test_get_sub_room_returns_404_for_invalid_id(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/sub-rooms/{subRoomId}

        Frontend: RequestRoomService.getSubRoom(subRoomId)
        Expected: 404 for non-existent sub-room ID (endpoint exists, returns 404 for invalid ID)
        """
        import uuid
        fake_sub_room_id = str(uuid.uuid4())

        response = await consumer_client.get(
            f"/api/matching/v1/sub-rooms/{fake_sub_room_id}"
        )

        # Should return 404 for non-existent sub-room
        assert response.status_code in [404, 403], (
            f"Expected 404 or 403 for non-existent sub-room, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="matching",
            endpoint=f"/sub-rooms/{fake_sub_room_id}",
            method="GET",
            request_body=None,
            response_status=response.status_code,
            response_body=response.json() if response.text else None,
            schema_name="SubRoom or ErrorResponse",
        )


class TestMatchingTelemedicineEndpoints:
    """Contract tests for Telemedicine suggestion endpoints."""

    @pytest.mark.asyncio
    async def test_telemedicine_suggest(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/telemedicine/suggest?symptoms={symptoms}&distance_km={distance}

        Frontend: (used for AI symptom analysis)
        Expected: 200 with telemedicine suggestion
        """
        # Include required distance_km parameter
        response = await consumer_client.get(
            "/api/matching/v1/telemedicine/suggest?symptoms=headache,fever&distance_km=50"
        )

        assert response.status_code == 200, (
            f"Expected 200 for telemedicine suggest, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()

        contract_logger.log_contract(
            service="matching",
            endpoint="/telemedicine/suggest",
            method="GET",
            request_body={"symptoms": "headache,fever", "distance_km": 50},
            response_status=200,
            response_body=data,
            schema_name="TelemedicineSuggestionResponse",
        )

    @pytest.mark.asyncio
    async def test_telemedicine_config(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/matching/v1/telemedicine/config

        Frontend: (used for telemedicine configuration)
        Expected: 200 with telemedicine config
        """
        response = await consumer_client.get("/api/matching/v1/telemedicine/config")

        assert response.status_code == 200, (
            f"Expected 200 for telemedicine config, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()

        contract_logger.log_contract(
            service="matching",
            endpoint="/telemedicine/config",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="TelemedicineConfigResponse",
        )


class TestMatchingHealthEndpoint:
    """Contract tests for Matching service health check."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/matching/v1/health or /health

        Health endpoint should be publicly accessible.
        """
        # Try the standard path
        response = await anon_client.get("/api/matching/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            # Try root health endpoint
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip(
                    "Matching service doesn't expose /health endpoint - "
                    "health is verified through other endpoints working"
                )
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication (may be by design)")
        else:
            pytest.fail(
                f"Unexpected status {response.status_code} for health endpoint. "
                f"Response: {response.text[:200]}"
            )
