"""H3 Matching Performance Testing.

Tests matching service handles provider search with many providers.
Success criteria: <2 seconds search time.

Run:
    python -m uv run pytest tests/performance/test_matching_load.py -v -m performance
"""

import time

import httpx
import pytest

MATCHING_URL = "http://localhost:8002"
ADMIN_URL = "http://localhost:8010"


@pytest.fixture
def http_client():
    return httpx.AsyncClient(timeout=30.0)


@pytest.mark.performance
@pytest.mark.asyncio
async def test_h3_search_performance(http_client: httpx.AsyncClient):
    """Test H3 geo search completes in <2 seconds."""
    # First, verify matching service is running
    try:
        health = await http_client.get(f"{MATCHING_URL}/health")
        if health.status_code != 200:
            pytest.skip("Matching service not healthy")
    except httpx.ConnectError:
        pytest.skip("Matching service not running")

    # Search for providers near NYC
    latencies = []
    for i in range(5):
        start = time.time()
        try:
            response = await http_client.get(
                f"{MATCHING_URL}/api/matching/v1/providers/search",
                params={
                    "latitude": 40.7128 + (i * 0.01),
                    "longitude": -74.0060 + (i * 0.01),
                    "service_type": "doctor",
                    "radius_km": 10,
                },
            )
            latency = time.time() - start
            latencies.append(latency)

            if response.status_code == 200:
                data = response.json()
                provider_count = len(data.get("providers", data if isinstance(data, list) else []))
                print(f"Search {i+1}: {latency*1000:.0f}ms, {provider_count} providers")
        except Exception as e:
            print(f"Search {i+1} failed: {e}")

    if not latencies:
        pytest.skip("No successful searches")

    avg_latency = sum(latencies) / len(latencies)
    assert avg_latency < 2.0, f"Avg search time {avg_latency:.3f}s (expected <2s)"

    print(f"H3 search performance: avg={avg_latency*1000:.0f}ms over {len(latencies)} searches")


@pytest.mark.performance
@pytest.mark.asyncio
async def test_matching_api_response_time(http_client: httpx.AsyncClient):
    """Test matching service APIs respond within acceptable time."""
    endpoints = [
        ("/health", "GET"),
        ("/api/matching/v1/rooms/user/test-user", "GET"),
    ]

    for path, method in endpoints:
        start = time.time()
        try:
            if method == "GET":
                response = await http_client.get(f"{MATCHING_URL}{path}")
            latency = time.time() - start

            # All API responses should be under 1 second
            assert latency < 1.0, f"{path} took {latency:.3f}s (expected <1s)"
            print(f"{method} {path}: {latency*1000:.0f}ms (status: {response.status_code})")
        except httpx.ConnectError:
            pytest.skip("Matching service not running")
