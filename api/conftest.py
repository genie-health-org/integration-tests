"""API test fixtures.

Provides authenticated API clients for different user roles.
"""
import pytest
import pytest_asyncio
from typing import AsyncGenerator

from config.test_accounts import (
    CONSUMER_ACCOUNT,
    PROVIDER_HEALTH_ACCOUNT,
    PROVIDER_LIFE_ACCOUNT,
    ADMIN_ACCOUNT,
)
from utils.api_client import APIClient


@pytest_asyncio.fixture
async def consumer_client() -> AsyncGenerator[APIClient, None]:
    """API client authenticated as consumer user."""
    async with APIClient(account=CONSUMER_ACCOUNT) as client:
        yield client


@pytest_asyncio.fixture
async def provider_health_client() -> AsyncGenerator[APIClient, None]:
    """API client authenticated as health provider."""
    async with APIClient(account=PROVIDER_HEALTH_ACCOUNT) as client:
        yield client


@pytest_asyncio.fixture
async def provider_life_client() -> AsyncGenerator[APIClient, None]:
    """API client authenticated as life/home services provider."""
    async with APIClient(account=PROVIDER_LIFE_ACCOUNT) as client:
        yield client


@pytest_asyncio.fixture
async def admin_client() -> AsyncGenerator[APIClient, None]:
    """API client authenticated as admin user."""
    async with APIClient(account=ADMIN_ACCOUNT) as client:
        yield client


@pytest_asyncio.fixture
async def anon_client() -> AsyncGenerator[APIClient, None]:
    """Unauthenticated API client for testing public endpoints."""
    async with APIClient() as client:
        yield client
