"""API client wrapper with authentication and payload logging.

Provides a convenient interface for making authenticated HTTP requests
to backend services, with automatic payload documentation generation.
"""
import httpx
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
import structlog

from config.environments import get_config
from config.test_accounts import TestAccount
from utils.auth import token_manager

logger = structlog.get_logger()


class APIClient:
    """HTTP client wrapper for API testing.

    Features:
    - Automatic authentication via OAuth2 tokens
    - Payload logging for documentation generation
    - Async context manager support
    """

    def __init__(
        self,
        account: Optional[TestAccount] = None,
        log_payloads: bool = True,
        base_url: Optional[str] = None,
    ):
        """Initialize API client.

        Args:
            account: Test account for authentication. If None, requests are unauthenticated.
            log_payloads: Whether to log request/response payloads to files.
            base_url: Override base URL. Defaults to environment config.
        """
        self.account = account
        self.log_payloads = log_payloads
        self.config = get_config()
        self.base_url = base_url or self.config.api_base_url
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self) -> "APIClient":
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=30.0,
        )
        return self

    async def __aexit__(self, *args):
        if self._client:
            await self._client.aclose()

    async def _get_headers(self) -> dict[str, str]:
        """Get request headers with authentication if account is set."""
        headers = {"Content-Type": "application/json"}
        if self.account:
            token = await token_manager.get_token(self.account)
            headers["Authorization"] = f"Bearer {token}"
        return headers

    async def get(
        self,
        path: str,
        params: Optional[dict[str, Any]] = None,
        **kwargs,
    ) -> httpx.Response:
        """Make GET request.

        Args:
            path: API endpoint path (e.g., '/api/gateway/v1/health')
            params: Query parameters
            **kwargs: Additional arguments passed to httpx

        Returns:
            HTTP response
        """
        headers = await self._get_headers()
        response = await self._client.get(path, headers=headers, params=params, **kwargs)
        self._log_request("GET", path, None, params, response)
        return response

    async def post(
        self,
        path: str,
        json_data: Any = None,
        **kwargs,
    ) -> httpx.Response:
        """Make POST request.

        Args:
            path: API endpoint path
            json_data: Request body as dictionary (will be JSON-encoded)
            **kwargs: Additional arguments passed to httpx

        Returns:
            HTTP response
        """
        headers = await self._get_headers()
        response = await self._client.post(path, headers=headers, json=json_data, **kwargs)
        self._log_request("POST", path, json_data, None, response)
        return response

    async def put(
        self,
        path: str,
        json_data: Any = None,
        **kwargs,
    ) -> httpx.Response:
        """Make PUT request."""
        headers = await self._get_headers()
        response = await self._client.put(path, headers=headers, json=json_data, **kwargs)
        self._log_request("PUT", path, json_data, None, response)
        return response

    async def patch(
        self,
        path: str,
        json_data: Any = None,
        **kwargs,
    ) -> httpx.Response:
        """Make PATCH request."""
        headers = await self._get_headers()
        response = await self._client.patch(path, headers=headers, json=json_data, **kwargs)
        self._log_request("PATCH", path, json_data, None, response)
        return response

    async def delete(
        self,
        path: str,
        params: Optional[dict[str, Any]] = None,
        **kwargs,
    ) -> httpx.Response:
        """Make DELETE request."""
        headers = await self._get_headers()
        response = await self._client.delete(path, headers=headers, params=params, **kwargs)
        self._log_request("DELETE", path, None, params, response)
        return response

    def _log_request(
        self,
        method: str,
        path: str,
        request_body: Any,
        params: Optional[dict[str, Any]],
        response: httpx.Response,
    ):
        """Log request/response for payload documentation.

        Creates JSON files in tests/payloads/{service}/ documenting
        the API contract for each endpoint.
        """
        if not self.log_payloads:
            return

        # Extract service name from path (e.g., /api/gateway/v1/health -> gateway)
        parts = path.strip("/").split("/")
        service = parts[1] if len(parts) > 1 else "unknown"

        payload_dir = Path("tests/payloads") / service
        payload_dir.mkdir(parents=True, exist_ok=True)

        # Parse response body
        try:
            response_body = response.json()
        except Exception:
            response_body = response.text[:1000] if response.text else None

        # Create payload documentation
        doc = {
            "timestamp": datetime.utcnow().isoformat(),
            "environment": self.config.name,
            "method": method,
            "path": path,
            "request": {
                "params": params,
                "body": request_body,
            },
            "response": {
                "status_code": response.status_code,
                "body": response_body,
            },
        }

        # Generate filename from endpoint
        path_without_query = path.split("?")[0]; endpoint_name = path_without_query.replace("/", "_").strip("_")[:50]; endpoint_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in endpoint_name)
        filename = f"{method.lower()}_{endpoint_name}_{response.status_code}.json"

        filepath = payload_dir / filename
        with open(filepath, "w") as f:
            json.dump(doc, f, indent=2, default=str)

        logger.debug(
            "Logged API payload",
            method=method,
            path=path,
            status=response.status_code,
            file=str(filepath),
        )
