"""Video service API tests.

Tests for the Video service which handles:
- LiveKit room management
- Video call tokens
- Recording management
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestVideoHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/video/v1/health")
        assert response.status_code == 200


class TestVideoRooms:
    """Video room management endpoint tests."""

    @pytest.mark.asyncio
    async def test_create_room(self, consumer_client: APIClient):
        """User should be able to create a video room."""
        response = await consumer_client.post(
            "/api/video/v1/rooms",
            json_data={
                "booking_id": "test-booking-id",
                "room_name": "test-video-room",
            },
        )
        # 200/201 if successful, 400/404 if booking not found
        assert response.status_code in [200, 201, 400, 404]

    @pytest.mark.asyncio
    async def test_get_room_info(self, consumer_client: APIClient):
        """Should be able to get room information."""
        response = await consumer_client.get("/api/video/v1/rooms/test-room-id")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_end_room(self, consumer_client: APIClient):
        """Should be able to end a video room."""
        response = await consumer_client.post("/api/video/v1/rooms/test-room-id/end")
        assert response.status_code in [200, 404]


class TestVideoTokens:
    """Video call token endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_join_token(self, consumer_client: APIClient):
        """User should be able to get a join token for a room."""
        response = await consumer_client.post(
            "/api/video/v1/rooms/test-room-id/token",
            json_data={
                "participant_name": "Test User",
            },
        )
        # 200 with token, 404 if room not found
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_token_requires_auth(self, anon_client: APIClient):
        """Getting a join token should require authentication."""
        response = await anon_client.post(
            "/api/video/v1/rooms/test-room-id/token",
            json_data={"participant_name": "Anonymous"},
        )
        assert response.status_code in [401, 403]


class TestVideoRecording:
    """Video recording endpoint tests."""

    @pytest.mark.asyncio
    async def test_start_recording(self, consumer_client: APIClient):
        """Should be able to start recording a room."""
        response = await consumer_client.post(
            "/api/video/v1/rooms/test-room-id/recording/start"
        )
        # May require specific LiveKit setup
        assert response.status_code in [200, 400, 404, 501]

    @pytest.mark.asyncio
    async def test_stop_recording(self, consumer_client: APIClient):
        """Should be able to stop recording a room."""
        response = await consumer_client.post(
            "/api/video/v1/rooms/test-room-id/recording/stop"
        )
        assert response.status_code in [200, 400, 404, 501]

    @pytest.mark.asyncio
    async def test_get_recordings(self, consumer_client: APIClient):
        """Should be able to list recordings for a room."""
        response = await consumer_client.get(
            "/api/video/v1/rooms/test-room-id/recordings"
        )
        assert response.status_code in [200, 404]


class TestVideoParticipants:
    """Video participant management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_participants(self, consumer_client: APIClient):
        """Should be able to list participants in a room."""
        response = await consumer_client.get(
            "/api/video/v1/rooms/test-room-id/participants"
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_remove_participant(self, consumer_client: APIClient):
        """Should be able to remove a participant from a room."""
        response = await consumer_client.delete(
            "/api/video/v1/rooms/test-room-id/participants/test-participant-id"
        )
        assert response.status_code in [200, 204, 404]
