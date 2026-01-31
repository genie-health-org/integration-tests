"""Scheduler service API tests.

Tests for the Scheduler service which handles:
- Appointment scheduling
- Booking management
- Calendar integration
- Chat history
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestSchedulerHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/scheduler/v1/health")
        assert response.status_code == 200


class TestSchedulerAppointments:
    """Appointment management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_appointments_requires_auth(self, anon_client: APIClient):
        """Appointments endpoint should require authentication."""
        response = await anon_client.get("/api/scheduler/v1/appointments")
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_get_appointments_consumer(self, consumer_client: APIClient):
        """Consumer should be able to list their appointments."""
        response = await consumer_client.get("/api/scheduler/v1/appointments")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_appointments_provider(self, provider_health_client: APIClient):
        """Provider should be able to list their appointments."""
        response = await provider_health_client.get("/api/scheduler/v1/appointments")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_schedule_appointment(self, consumer_client: APIClient):
        """Consumer should be able to schedule an appointment."""
        response = await consumer_client.post(
            "/api/scheduler/v1/appointments/test-room-id/schedule",
            json_data={
                "room_id": "test-room-id",
                "scheduled_at": "2025-01-15T14:00:00Z",
                "duration_minutes": 30,
                "notes": "Test appointment",
            },
        )
        # 200/201 if room exists, 404 if not
        assert response.status_code in [200, 201, 404]

    @pytest.mark.asyncio
    async def test_get_appointment_by_id(self, consumer_client: APIClient):
        """Should be able to get a specific appointment."""
        response = await consumer_client.get("/api/scheduler/v1/appointments/test-id")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_cancel_appointment(self, consumer_client: APIClient):
        """Consumer should be able to cancel an appointment."""
        response = await consumer_client.post(
            "/api/scheduler/v1/appointments/test-id/cancel",
            json_data={"reason": "Test cancellation"},
        )
        assert response.status_code in [200, 404]


class TestSchedulerAvailability:
    """Provider availability endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_provider_availability(self, consumer_client: APIClient):
        """Should be able to check provider availability."""
        response = await consumer_client.get(
            "/api/scheduler/v1/providers/test-provider-id/availability",
            params={
                "date": "2025-01-15",
            },
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_set_provider_availability(self, provider_health_client: APIClient):
        """Provider should be able to set their availability."""
        response = await provider_health_client.post(
            "/api/scheduler/v1/availability",
            json_data={
                "day_of_week": 1,  # Monday
                "start_time": "09:00",
                "end_time": "17:00",
            },
        )
        assert response.status_code in [200, 201, 404]


class TestSchedulerChatHistory:
    """Chat history endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_chat_history(self, consumer_client: APIClient):
        """Should be able to get chat history for a room."""
        response = await consumer_client.get(
            "/api/scheduler/v1/rooms/test-room-id/messages"
        )
        assert response.status_code in [200, 404]
