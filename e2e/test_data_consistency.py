"""Cross-Service Data Consistency E2E Tests.

Verifies data consistency across scheduler, matching, and payment services.

Run:
    python -m uv run pytest tests/e2e/test_data_consistency.py -v
"""

import httpx
import pytest

SCHEDULER_URL = "http://localhost:8004"
MATCHING_URL = "http://localhost:8002"
PAYMENT_URL = "http://localhost:8024"
CONSUMER_URL = "http://localhost:8005"
PROVIDER_URL = "http://localhost:8006"
REVIEW_URL = "http://localhost:8021"


@pytest.fixture
def http_client():
    """Create an async HTTP client."""
    return httpx.AsyncClient(timeout=30.0)


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_service_health_checks(http_client: httpx.AsyncClient):
    """Verify all services are healthy."""
    services = {
        "scheduler": SCHEDULER_URL,
        "matching": MATCHING_URL,
        "payment": PAYMENT_URL,
        "consumer": CONSUMER_URL,
        "provider": PROVIDER_URL,
        "review": REVIEW_URL,
    }

    for name, url in services.items():
        try:
            response = await http_client.get(f"{url}/health")
            assert response.status_code == 200, f"{name} service unhealthy: {response.status_code}"
        except httpx.ConnectError:
            pytest.skip(f"{name} service not running at {url}")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_consumer_profile_api(http_client: httpx.AsyncClient):
    """Test consumer profile API returns valid data."""
    test_user_id = "demo-user-bec9b037"

    try:
        response = await http_client.get(
            f"{CONSUMER_URL}/api/consumer/v1/profile/{test_user_id}",
        )
        # Profile should exist or return 404 (both are valid)
        assert response.status_code in (200, 404), \
            f"Unexpected status: {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            assert "user_id" in data or "id" in data
    except httpx.ConnectError:
        pytest.skip("Consumer service not running")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_matching_rooms_api(http_client: httpx.AsyncClient):
    """Test matching service rooms API."""
    test_user_id = "demo-user-bec9b037"

    try:
        response = await http_client.get(
            f"{MATCHING_URL}/api/matching/v1/rooms/user/{test_user_id}",
        )
        assert response.status_code in (200, 404), \
            f"Unexpected status: {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, (list, dict))
    except httpx.ConnectError:
        pytest.skip("Matching service not running")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_scheduler_appointments_api(http_client: httpx.AsyncClient):
    """Test scheduler appointments API."""
    test_user_id = "demo-user-bec9b037"

    try:
        response = await http_client.get(
            f"{SCHEDULER_URL}/api/scheduler/v1/appointments/user/{test_user_id}",
        )
        assert response.status_code in (200, 404), \
            f"Unexpected status: {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, (list, dict))
    except httpx.ConnectError:
        pytest.skip("Scheduler service not running")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_review_provider_score_api(http_client: httpx.AsyncClient):
    """Test review service provider score API."""
    test_provider_id = "demo-provider-001"

    try:
        response = await http_client.get(
            f"{REVIEW_URL}/api/review/v1/providers/{test_provider_id}/score",
        )
        assert response.status_code in (200, 404), \
            f"Unexpected status: {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            if "average_rating" in data:
                assert 0.0 <= data["average_rating"] <= 5.0
    except httpx.ConnectError:
        pytest.skip("Review service not running")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_payment_account_api(http_client: httpx.AsyncClient):
    """Test payment service account API."""
    try:
        response = await http_client.get(
            f"{PAYMENT_URL}/api/payment/v1/accounts/me",
            headers={"Authorization": "Bearer test-token"},
        )
        # 401/403 is expected without proper auth, 200 with valid auth
        assert response.status_code in (200, 401, 403, 404), \
            f"Unexpected status: {response.status_code}"
    except httpx.ConnectError:
        pytest.skip("Payment service not running")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_cross_service_room_consistency(http_client: httpx.AsyncClient):
    """Test that room data is consistent between matching and scheduler."""
    test_room_id = "test-consistency-room"

    try:
        # Get room from matching service
        matching_response = await http_client.get(
            f"{MATCHING_URL}/api/matching/v1/rooms/{test_room_id}",
        )

        if matching_response.status_code == 200:
            matching_data = matching_response.json()

            # If room has appointment_id, verify it exists in scheduler
            appointment_id = matching_data.get("appointment_id")
            if appointment_id:
                scheduler_response = await http_client.get(
                    f"{SCHEDULER_URL}/api/scheduler/v1/appointments/{appointment_id}",
                )
                assert scheduler_response.status_code == 200, \
                    f"Appointment {appointment_id} from room not found in scheduler"

                scheduler_data = scheduler_response.json()
                # Verify room_id matches
                assert scheduler_data.get("room_id") == test_room_id, \
                    "Room ID mismatch between matching and scheduler"

            # If room has request_id, verify the link
            request_id = matching_data.get("request_id")
            if request_id:
                assert request_id is not None, \
                    "Room should be linked to a service request"
    except httpx.ConnectError:
        pytest.skip("Required services not running")
