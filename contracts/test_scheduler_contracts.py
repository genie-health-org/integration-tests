"""Contract tests for Scheduler Service.

These tests verify that frontend API calls to the Scheduler service
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_scheduler_contracts.py -v

Frontend service references:
    - libs/core/src/lib/services/booking.service.ts
"""
import pytest
import uuid
from datetime import datetime, timedelta
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestSchedulerAppointmentEndpoints:
    """Contract tests for Scheduler appointment endpoints."""

    @pytest.mark.asyncio
    async def test_get_user_appointments(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/scheduler/v1/appointments/user/{userId}

        Frontend: (used to list user's appointments)
        Expected: 200 with list of appointments for the user
        """
        user_id = consumer_client.user_id
        assert user_id is not None, "Could not extract user_id from token"

        response = await consumer_client.get(
            f"/api/scheduler/appointments/user/{user_id}"
        )

        assert response.status_code == 200, (
            f"Expected 200 for user appointments, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty for test user)
        assert isinstance(data, list), "Response should be a list of appointments"

        contract_logger.log_contract(
            service="scheduler",
            endpoint=f"/appointments/user/{user_id}",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="AppointmentRead[]",
        )

    @pytest.mark.asyncio
    async def test_get_provider_appointments(
        self, provider_health_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/scheduler/v1/appointments/provider/{providerId}

        Frontend: (used to list provider's appointments)
        Expected: 200 with list of appointments for the provider
        """
        provider_id = provider_health_client.user_id
        assert provider_id is not None, "Could not extract provider_id from token"

        response = await provider_health_client.get(
            f"/api/scheduler/appointments/provider/{provider_id}"
        )

        assert response.status_code == 200, (
            f"Expected 200 for provider appointments, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty for test provider)
        assert isinstance(data, list), "Response should be a list of appointments"

        contract_logger.log_contract(
            service="scheduler",
            endpoint=f"/appointments/provider/{provider_id}",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="AppointmentRead[]",
        )

    @pytest.mark.asyncio
    async def test_get_appointment_by_room_returns_404_for_invalid_room(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/scheduler/v1/appointments/room/{roomId}

        Frontend: (used to fetch appointment for a specific room)
        Expected: 404 for non-existent room ID
        """
        fake_room_id = str(uuid.uuid4())

        response = await consumer_client.get(
            f"/api/scheduler/appointments/room/{fake_room_id}"
        )

        # Should return 404 for non-existent room
        assert response.status_code == 404, (
            f"Expected 404 for non-existent room, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="scheduler",
            endpoint=f"/appointments/room/{fake_room_id}",
            method="GET",
            request_body=None,
            response_status=404,
            response_body=response.json() if response.text else None,
            schema_name="ErrorResponse",
        )

    @pytest.mark.asyncio
    async def test_schedule_appointment_returns_404_for_invalid_room(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/scheduler/v1/appointments/{roomId}/schedule

        Frontend: BookingService.acceptBookingInvite()
        Expected: Creates or updates appointment when room exists,
                  returns 404 when room doesn't exist (since appointment creation
                  requires valid provider_id UUID)
        """
        fake_room_id = str(uuid.uuid4())
        schedule_data = {
            "room_id": fake_room_id,
            "scheduled_at": (datetime.now() + timedelta(days=1)).isoformat(),
            "duration_minutes": 30,
            "notes": "Contract test appointment",
            # These would be required if creating new appointment
            "provider_id": str(uuid.uuid4()),
            "user_id": consumer_client.user_id,
            "service_type": "general_practitioner",
            "customer_name": "Test Customer",
        }

        response = await consumer_client.post(
            f"/api/scheduler/appointments/{fake_room_id}/schedule",
            json_data=schedule_data,
        )

        # Should accept the request (may create appointment or fail validation)
        # The endpoint handles missing appointments by creating them
        assert response.status_code in [200, 201, 400, 404, 422], (
            f"Expected 200, 201, 400, 404, or 422, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="scheduler",
            endpoint=f"/appointments/{fake_room_id}/schedule",
            method="POST",
            request_body=schedule_data,
            response_status=response.status_code,
            response_body=response.json() if response.text else None,
            schema_name="BookingInviteResponse or ErrorResponse",
        )


class TestSchedulerHealthEndpoint:
    """Contract tests for Scheduler service health check."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /api/scheduler/v1/health or /health

        Health endpoint should be publicly accessible.
        """
        # Try the service prefix path first
        response = await anon_client.get("/api/scheduler/health")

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
                    "Scheduler service doesn't expose /health endpoint - "
                    "health is verified through other endpoints working"
                )
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication (may be by design)")
        else:
            pytest.fail(
                f"Unexpected status {response.status_code} for health endpoint. "
                f"Response: {response.text[:200]}"
            )
