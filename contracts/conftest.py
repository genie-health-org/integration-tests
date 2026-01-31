"""Contract test fixtures with schema validation.

Provides authenticated API clients and validation helpers for contract tests.
"""
import pytest
import pytest_asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator, Any, Type
from pydantic import BaseModel, ValidationError

from config.test_accounts import (
    CONSUMER_ACCOUNT,
    PROVIDER_HEALTH_ACCOUNT,
    PROVIDER_LIFE_ACCOUNT,
    ADMIN_ACCOUNT,
    LIFE_CONSUMER_ACCOUNT,
)
from utils.api_client import APIClient
from utils.auth import token_manager
from utils.token_utils import get_user_id_from_token


class ContractValidationError(Exception):
    """Raised when response doesn't match expected contract."""
    pass


class ContractLogger:
    """Logs API contracts for documentation."""

    def __init__(self, output_dir: Path = None):
        if output_dir is None:
            output_dir = Path(__file__).parent / "payloads"
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def log_contract(
        self,
        service: str,
        endpoint: str,
        method: str,
        request_body: Any,
        response_status: int,
        response_body: Any,
        schema_name: str = None,
    ):
        """Log a contract for documentation."""
        contract = {
            "timestamp": datetime.utcnow().isoformat(),
            "service": service,
            "endpoint": endpoint,
            "method": method,
            "request": request_body,
            "response": {
                "status_code": response_status,
                "body": response_body,
                "schema": schema_name,
            },
        }

        # Sanitize endpoint for filename
        safe_endpoint = endpoint.replace("/", "_").replace("{", "").replace("}", "").strip("_")[:50]
        filename = f"{service}_{method.lower()}_{safe_endpoint}_{response_status}.json"

        filepath = self.output_dir / filename
        with open(filepath, "w") as f:
            json.dump(contract, f, indent=2, default=str)


def validate_response_schema(
    response_data: dict,
    schema: Type[BaseModel],
    endpoint: str,
) -> BaseModel:
    """Validate response against Pydantic schema.

    Args:
        response_data: Response JSON as dictionary
        schema: Pydantic model class to validate against
        endpoint: Endpoint name for error messages

    Returns:
        Validated Pydantic model instance

    Raises:
        ContractValidationError: If validation fails
    """
    try:
        return schema.model_validate(response_data)
    except ValidationError as e:
        raise ContractValidationError(
            f"Response for {endpoint} doesn't match schema {schema.__name__}:\n"
            f"Errors: {e.errors()}\n"
            f"Actual response: {json.dumps(response_data, indent=2, default=str)}"
        )


def assert_response_matches_contract(
    response,
    expected_status: int,
    schema: Type[BaseModel] = None,
    endpoint: str = "",
) -> dict:
    """Assert response status and optionally validate against schema.

    Args:
        response: httpx Response object
        expected_status: Expected HTTP status code
        schema: Optional Pydantic model to validate against
        endpoint: Endpoint name for error messages

    Returns:
        Response JSON as dictionary

    Raises:
        AssertionError: If status code doesn't match or schema validation fails
    """
    assert response.status_code == expected_status, (
        f"Expected {expected_status}, got {response.status_code}. "
        f"Endpoint: {endpoint}. Response: {response.text[:500]}"
    )

    data = response.json()

    if schema:
        try:
            schema.model_validate(data)
        except ValidationError as e:
            raise AssertionError(
                f"Response schema mismatch for {endpoint}:\n"
                f"Errors: {e.errors()}\n"
                f"Actual response: {json.dumps(data, indent=2, default=str)}"
            )

    return data


@pytest.fixture
def contract_logger():
    """Provide contract logger instance."""
    return ContractLogger()


# =============================================================================
# Authenticated Clients
# =============================================================================

@pytest_asyncio.fixture
async def consumer_client() -> AsyncGenerator[APIClient, None]:
    """Health consumer client (health.patient)."""
    async with APIClient(account=CONSUMER_ACCOUNT) as client:
        # Store user_id from token for tests
        token = await token_manager.get_token(CONSUMER_ACCOUNT)
        client.user_id = get_user_id_from_token(token)
        yield client


@pytest_asyncio.fixture
async def life_consumer_client() -> AsyncGenerator[APIClient, None]:
    """Life consumer client (life.user)."""
    async with APIClient(account=LIFE_CONSUMER_ACCOUNT) as client:
        token = await token_manager.get_token(LIFE_CONSUMER_ACCOUNT)
        client.user_id = get_user_id_from_token(token)
        yield client


@pytest_asyncio.fixture
async def provider_health_client() -> AsyncGenerator[APIClient, None]:
    """Health provider client (health.doctor)."""
    async with APIClient(account=PROVIDER_HEALTH_ACCOUNT) as client:
        token = await token_manager.get_token(PROVIDER_HEALTH_ACCOUNT)
        client.user_id = get_user_id_from_token(token)
        yield client


@pytest_asyncio.fixture
async def provider_life_client() -> AsyncGenerator[APIClient, None]:
    """Life provider client (life.provider)."""
    async with APIClient(account=PROVIDER_LIFE_ACCOUNT) as client:
        token = await token_manager.get_token(PROVIDER_LIFE_ACCOUNT)
        client.user_id = get_user_id_from_token(token)
        yield client


@pytest_asyncio.fixture
async def admin_client() -> AsyncGenerator[APIClient, None]:
    """Admin client."""
    async with APIClient(account=ADMIN_ACCOUNT) as client:
        token = await token_manager.get_token(ADMIN_ACCOUNT)
        client.user_id = get_user_id_from_token(token)
        yield client


@pytest_asyncio.fixture
async def anon_client() -> AsyncGenerator[APIClient, None]:
    """Unauthenticated client."""
    async with APIClient() as client:
        client.user_id = None
        yield client
