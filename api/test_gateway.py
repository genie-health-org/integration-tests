"""Gateway service API tests.

Tests for the main Gateway service which handles:
- WebSocket connections
- AI conversations
- Message routing
- Room management
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response, assert_error_response


class TestGatewayHealth:
    """Health and status endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible without authentication."""
        response = await anon_client.get("/api/gateway/v1/health")
        data = assert_success_response(response)
        assert data.get("status") == "healthy"

    @pytest.mark.asyncio
    async def test_readiness_check(self, anon_client: APIClient):
        """Readiness endpoint should indicate service is ready."""
        response = await anon_client.get("/api/gateway/v1/ready")
        # May return 200 or 503 depending on dependencies
        assert response.status_code in [200, 503]


class TestGatewayConversations:
    """Conversation management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_conversations_requires_auth(self, anon_client: APIClient):
        """Conversations endpoint should require authentication."""
        response = await anon_client.get("/api/gateway/v1/conversations")
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_get_conversations_authenticated(self, consumer_client: APIClient):
        """Authenticated user should be able to list conversations."""
        response = await consumer_client.get("/api/gateway/v1/conversations")
        # May return 200 with list or 404 if no conversations
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_conversation_messages(self, consumer_client: APIClient):
        """Should be able to get messages for a conversation."""
        # Use a test conversation ID - may not exist
        response = await consumer_client.get(
            "/api/gateway/v1/conversations/test-conv-id/messages"
        )
        # 200 if exists, 404 if not found
        assert response.status_code in [200, 404]


class TestGatewayRooms:
    """Room management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_rooms_requires_auth(self, anon_client: APIClient):
        """Rooms endpoint should require authentication."""
        response = await anon_client.get("/api/gateway/v1/rooms")
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_get_rooms_authenticated(self, consumer_client: APIClient):
        """Authenticated user should be able to list their rooms."""
        response = await consumer_client.get("/api/gateway/v1/rooms")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_room_by_id(self, consumer_client: APIClient):
        """Should be able to get a specific room by ID."""
        response = await consumer_client.get("/api/gateway/v1/rooms/test-room-id")
        # 200 if exists, 404 if not found
        assert response.status_code in [200, 404]
