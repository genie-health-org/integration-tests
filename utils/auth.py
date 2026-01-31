"""Authentication utilities for test execution.

Handles OAuth2 token acquisition from Keycloak for test accounts.
"""
import httpx
from typing import Optional
import structlog

from config.environments import get_config
from config.test_accounts import TestAccount

logger = structlog.get_logger()


class TokenManager:
    """Manages OAuth2 tokens for test accounts.

    Caches tokens per account to avoid repeated authentication requests.
    """

    def __init__(self):
        self._tokens: dict[str, str] = {}
        self._config = get_config()

    async def get_token(self, account: TestAccount) -> str:
        """Get access token for account, fetching if not cached.

        Args:
            account: Test account to get token for

        Returns:
            OAuth2 access token string
        """
        cache_key = f"{account.username}:{account.client_id}"

        if cache_key not in self._tokens:
            self._tokens[cache_key] = await self._fetch_token(account)

        return self._tokens[cache_key]

    async def _fetch_token(self, account: TestAccount) -> str:
        """Fetch new token from Keycloak using password grant.

        Args:
            account: Test account credentials

        Returns:
            Access token string

        Raises:
            httpx.HTTPStatusError: If authentication fails
        """
        token_url = (
            f"{self._config.keycloak_url}/realms/"
            f"{self._config.keycloak_realm}/protocol/openid-connect/token"
        )

        logger.debug(
            "Fetching token from Keycloak",
            username=account.username,
            client_id=account.client_id,
            token_url=token_url,
        )

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                token_url,
                data={
                    "grant_type": "password",
                    "client_id": account.client_id,
                    "username": account.username,
                    "password": account.password,
                },
            )
            response.raise_for_status()
            token_data = response.json()
            logger.debug("Token acquired successfully", username=account.username)
            return token_data["access_token"]

    def clear(self):
        """Clear all cached tokens."""
        self._tokens.clear()

    def clear_for_account(self, account: TestAccount):
        """Clear cached token for a specific account."""
        cache_key = f"{account.username}:{account.client_id}"
        self._tokens.pop(cache_key, None)


# Global token manager instance
token_manager = TokenManager()
