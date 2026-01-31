"""WebSocket test client for Gateway connections.

Provides a convenient interface for testing WebSocket-based features
like real-time messaging, provider notifications, and AI conversations.
"""
import asyncio
import json
from typing import Any, Callable, Optional
import websockets
from websockets.client import WebSocketClientProtocol
import structlog

from config.environments import get_config
from config.test_accounts import TestAccount
from config.services import get_websocket_url
from utils.auth import token_manager

logger = structlog.get_logger()


class WebSocketTestClient:
    """WebSocket client for testing Gateway connections.

    Supports both user and provider WebSocket connections with
    authentication via OAuth2 tokens.
    """

    def __init__(
        self,
        user_id: str,
        account: Optional[TestAccount] = None,
        is_provider: bool = False,
    ):
        """Initialize WebSocket client.

        Args:
            user_id: The user or provider ID for the connection
            account: Test account for authentication. If None, unauthenticated.
            is_provider: Whether this is a provider connection
        """
        self.user_id = user_id
        self.account = account
        self.is_provider = is_provider
        self.config = get_config()
        self._ws: Optional[WebSocketClientProtocol] = None
        self._messages: list[dict] = []
        self._connected = False

    async def connect(self) -> None:
        """Establish WebSocket connection."""
        token = ""
        if self.account:
            token = await token_manager.get_token(self.account)

        url = get_websocket_url(self.user_id, is_provider=self.is_provider)
        if token:
            url = f"{url}?token={token}"

        logger.debug(
            "Connecting WebSocket",
            user_id=self.user_id,
            is_provider=self.is_provider,
            url=url[:100] + "...",
        )

        self._ws = await websockets.connect(url)
        self._connected = True

        # Receive and store welcome message
        try:
            welcome = await asyncio.wait_for(self._ws.recv(), timeout=5.0)
            self._messages.append(json.loads(welcome))
            logger.debug("WebSocket connected", welcome_type=self._messages[-1].get("type"))
        except asyncio.TimeoutError:
            logger.debug("No welcome message received (may be expected)")

    async def send(self, message: dict) -> None:
        """Send message to server.

        Args:
            message: Message dict to send (will be JSON-encoded)
        """
        if not self._ws:
            raise RuntimeError("WebSocket not connected")

        await self._ws.send(json.dumps(message))
        logger.debug("Sent WebSocket message", type=message.get("type"))

    async def receive(self, timeout: float = 10.0) -> dict:
        """Receive next message from server.

        Args:
            timeout: Maximum seconds to wait

        Returns:
            Parsed message dict

        Raises:
            TimeoutError: If no message received within timeout
        """
        if not self._ws:
            raise RuntimeError("WebSocket not connected")

        msg = await asyncio.wait_for(self._ws.recv(), timeout=timeout)
        parsed = json.loads(msg)
        self._messages.append(parsed)
        logger.debug("Received WebSocket message", type=parsed.get("type"))
        return parsed

    async def receive_until(
        self,
        predicate: Callable[[dict], bool],
        timeout: float = 30.0,
    ) -> dict:
        """Receive messages until predicate returns True.

        Useful for waiting for a specific message type or condition.

        Args:
            predicate: Function that returns True when desired message found
            timeout: Maximum total seconds to wait

        Returns:
            The message that matched the predicate

        Raises:
            TimeoutError: If predicate not satisfied within timeout
        """
        deadline = asyncio.get_event_loop().time() + timeout

        while asyncio.get_event_loop().time() < deadline:
            remaining = deadline - asyncio.get_event_loop().time()
            try:
                msg = await self.receive(timeout=remaining)
                if predicate(msg):
                    return msg
            except asyncio.TimeoutError:
                break

        raise TimeoutError(f"Predicate not satisfied within {timeout}s")

    async def receive_by_type(self, message_type: str, timeout: float = 30.0) -> dict:
        """Wait for a message of a specific type.

        Args:
            message_type: The 'type' field value to wait for
            timeout: Maximum seconds to wait

        Returns:
            The message with matching type
        """
        return await self.receive_until(
            lambda m: m.get("type") == message_type,
            timeout=timeout,
        )

    async def close(self) -> None:
        """Close WebSocket connection."""
        if self._ws:
            await self._ws.close()
            self._connected = False
            logger.debug("WebSocket closed", user_id=self.user_id)

    @property
    def messages(self) -> list[dict]:
        """All received messages (copy)."""
        return self._messages.copy()

    @property
    def is_connected(self) -> bool:
        """Whether WebSocket is currently connected."""
        return self._connected and self._ws is not None

    async def __aenter__(self) -> "WebSocketTestClient":
        await self.connect()
        return self

    async def __aexit__(self, *args):
        await self.close()
