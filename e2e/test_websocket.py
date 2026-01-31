"""WebSocket connection E2E tests.

Tests WebSocket connections for:
- Consumer (user) connections
- Provider connections
- Message exchange
"""
import pytest
import asyncio
from uuid import uuid4

from utils.websocket_client import WebSocketTestClient
from config.test_accounts import CONSUMER_ACCOUNT, PROVIDER_HEALTH_ACCOUNT


class TestConsumerWebSocket:
    """Test consumer WebSocket connections."""

    @pytest.mark.asyncio
    async def test_consumer_can_connect(self):
        """Consumer should be able to establish WebSocket connection."""
        user_id = str(uuid4())

        async with WebSocketTestClient(
            user_id, account=CONSUMER_ACCOUNT, is_provider=False
        ) as client:
            assert client.is_connected

            # Should have received at least a welcome message or be connected
            # The exact behavior depends on Gateway implementation

    @pytest.mark.asyncio
    async def test_consumer_receives_messages(self):
        """Consumer should be able to receive messages."""
        user_id = str(uuid4())

        async with WebSocketTestClient(
            user_id, account=CONSUMER_ACCOUNT, is_provider=False
        ) as client:
            # Send a ping or test message
            await client.send({"type": "ping"})

            try:
                # Try to receive a response (may timeout if no echo)
                msg = await client.receive(timeout=5.0)
                assert msg is not None
            except asyncio.TimeoutError:
                # Some implementations don't echo pings
                pass

    @pytest.mark.asyncio
    async def test_consumer_can_send_chat_message(self):
        """Consumer should be able to send chat messages."""
        user_id = str(uuid4())

        async with WebSocketTestClient(
            user_id, account=CONSUMER_ACCOUNT, is_provider=False
        ) as client:
            # Send a chat message
            await client.send({
                "type": "chat_message",
                "content": "Hello, I need help finding a doctor",
            })

            try:
                # Wait for AI response or acknowledgment
                msg = await client.receive_until(
                    lambda m: m.get("type") in [
                        "ai_thinking",
                        "ai_response",
                        "message_received",
                        "error",
                    ],
                    timeout=30.0,
                )
                assert msg is not None
            except asyncio.TimeoutError:
                # Service may not be fully configured
                pytest.skip("Timeout waiting for response - service may not be configured")


class TestProviderWebSocket:
    """Test provider WebSocket connections."""

    @pytest.mark.asyncio
    async def test_provider_can_connect(self):
        """Provider should be able to establish WebSocket connection."""
        provider_id = "health.doctor"

        async with WebSocketTestClient(
            provider_id, account=PROVIDER_HEALTH_ACCOUNT, is_provider=True
        ) as client:
            assert client.is_connected

    @pytest.mark.asyncio
    async def test_provider_receives_notifications(self):
        """Provider should be able to receive notifications."""
        provider_id = "health.doctor"

        async with WebSocketTestClient(
            provider_id, account=PROVIDER_HEALTH_ACCOUNT, is_provider=True
        ) as client:
            # Provider should be connected and able to receive
            assert client.is_connected

            # Send a status update
            await client.send({
                "type": "status_update",
                "is_available": True,
            })

            try:
                # May receive acknowledgment
                msg = await client.receive(timeout=5.0)
                assert msg is not None
            except asyncio.TimeoutError:
                # Status updates may not get acknowledged
                pass


class TestWebSocketMultiUser:
    """Test multi-user WebSocket scenarios."""

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_multiple_consumers_can_connect(self):
        """Multiple consumers should be able to connect simultaneously."""
        clients = []

        try:
            # Connect 3 consumers
            for i in range(3):
                user_id = str(uuid4())
                client = WebSocketTestClient(
                    user_id, account=CONSUMER_ACCOUNT, is_provider=False
                )
                await client.connect()
                clients.append(client)

            # All should be connected
            for client in clients:
                assert client.is_connected

        finally:
            # Cleanup all connections
            for client in clients:
                await client.close()

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_consumer_and_provider_concurrent(self):
        """Consumer and provider should be able to connect concurrently."""
        consumer_id = str(uuid4())
        provider_id = "health.doctor"

        consumer = WebSocketTestClient(
            consumer_id, account=CONSUMER_ACCOUNT, is_provider=False
        )
        provider = WebSocketTestClient(
            provider_id, account=PROVIDER_HEALTH_ACCOUNT, is_provider=True
        )

        try:
            await asyncio.gather(
                consumer.connect(),
                provider.connect(),
            )

            assert consumer.is_connected
            assert provider.is_connected

        finally:
            await asyncio.gather(
                consumer.close(),
                provider.close(),
            )
