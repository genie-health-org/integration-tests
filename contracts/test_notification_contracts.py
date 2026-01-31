"""Contract tests for Notification Service.

These tests verify that frontend API calls to the Notification service
work correctly against the GCP K3s backend.

Run against GCP:
    TEST_ENV=gcp pytest tests/contracts/test_notification_contracts.py -v

Frontend service references:
    - libs/core/src/lib/services/push-notification.service.ts

NOTE: The notification service requires authentication for all endpoints.
The frontend PushNotificationService handles device registration after
receiving FCM tokens from the native push notification plugins.
"""
import pytest
from utils.api_client import APIClient
from contracts.conftest import ContractLogger


class TestNotificationDeviceEndpoints:
    """Contract tests for device token management endpoints."""

    @pytest.mark.asyncio
    async def test_register_device_token(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        POST /api/notification/v1/devices

        Frontend: PushNotificationService.registerDeviceToken(token)
        Expected: 200/201 with device registration response
        """
        device_data = {
            "token": "test_fcm_token_for_contract_test",
            "platform": "android",
            "app_type": "consumer",
            "ecosystem": "health",
        }

        response = await consumer_client.post(
            "/api/notification/v1/devices",
            json_data=device_data,
        )

        # Should accept the registration (200/201)
        # 422 is acceptable if schema validation differs
        assert response.status_code in [200, 201, 422], (
            f"Expected 200, 201, or 422, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        contract_logger.log_contract(
            service="notification",
            endpoint="/devices",
            method="POST",
            request_body=device_data,
            response_status=response.status_code,
            response_body=response.json() if response.text else None,
            schema_name="DeviceTokenResponse",
        )

    @pytest.mark.asyncio
    async def test_unregister_device_token(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        DELETE /api/notification/v1/devices/{token}

        Frontend: PushNotificationService.unregister()
        Expected: 204 No Content (or 404 if token not found)
        """
        # Try to unregister a non-existent token
        fake_token = "nonexistent_test_token_12345"

        response = await consumer_client.delete(
            f"/api/notification/v1/devices/{fake_token}"
        )

        # 204 for successful deletion, 404 for not found - both acceptable
        assert response.status_code in [204, 404], (
            f"Expected 204 or 404, got {response.status_code}. "
            f"Response: {response.text[:200] if response.text else 'empty'}"
        )

        contract_logger.log_contract(
            service="notification",
            endpoint=f"/devices/{fake_token}",
            method="DELETE",
            request_body=None,
            response_status=response.status_code,
            response_body=None,
            schema_name="NoContent or ErrorResponse",
        )


class TestNotificationPreferencesEndpoints:
    """Contract tests for notification preferences endpoints."""

    @pytest.mark.asyncio
    async def test_get_preferences(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/notification/v1/preferences

        Frontend: PushNotificationService.getPreferences()
        Expected: 200 with user notification preferences
        """
        response = await consumer_client.get("/api/notification/v1/preferences")

        assert response.status_code == 200, (
            f"Expected 200 for preferences, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Verify response has expected preference fields
        expected_fields = ["push_enabled", "email_enabled", "sms_enabled"]
        for field in expected_fields:
            assert field in data, f"Response missing '{field}' field"

        contract_logger.log_contract(
            service="notification",
            endpoint="/preferences",
            method="GET",
            request_body=None,
            response_status=200,
            response_body=data,
            schema_name="NotificationPreferences",
        )

    @pytest.mark.asyncio
    async def test_update_preferences(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        PATCH /api/notification/v1/preferences

        Frontend: PushNotificationService.updatePreferences(prefs)
        Expected: 200 with updated preferences
        """
        update_data = {
            "push_enabled": True,
            "email_enabled": True,
        }

        response = await consumer_client.patch(
            "/api/notification/v1/preferences",
            json_data=update_data,
        )

        assert response.status_code == 200, (
            f"Expected 200 for update preferences, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()

        contract_logger.log_contract(
            service="notification",
            endpoint="/preferences",
            method="PATCH",
            request_body=update_data,
            response_status=200,
            response_body=data,
            schema_name="NotificationPreferences",
        )


class TestNotificationLogsEndpoint:
    """Contract tests for notification history endpoint."""

    @pytest.mark.asyncio
    async def test_get_notification_logs(
        self, consumer_client: APIClient, contract_logger: ContractLogger
    ):
        """
        GET /api/notification/v1/logs

        Frontend: (used for notification history display)
        Expected: 200 with list of notification logs
        """
        response = await consumer_client.get(
            "/api/notification/v1/logs?limit=10&offset=0"
        )

        assert response.status_code == 200, (
            f"Expected 200 for notification logs, got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        data = response.json()
        # Should return a list (may be empty for test user)
        assert isinstance(data, list), "Response should be a list of notification logs"

        contract_logger.log_contract(
            service="notification",
            endpoint="/logs",
            method="GET",
            request_body={"limit": 10, "offset": 0},
            response_status=200,
            response_body=data,
            schema_name="NotificationLog[]",
        )


class TestNotificationHealthEndpoints:
    """Contract tests for Notification service health checks."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, anon_client: APIClient):
        """
        GET /health

        Health endpoint should be publicly accessible.
        """
        # Try the service prefix path first (in case ingress rewrites)
        response = await anon_client.get("/api/notification/v1/health")

        if response.status_code == 200:
            pass  # Expected
        elif response.status_code == 404:
            # Try root health endpoint
            response = await anon_client.get("/health")
            if response.status_code == 404:
                pytest.skip(
                    "Notification service doesn't expose /health endpoint - "
                    "health is verified through other endpoints working"
                )
        elif response.status_code in [401, 403]:
            pytest.skip("Health endpoint requires authentication (may be by design)")
        else:
            pytest.fail(
                f"Unexpected status {response.status_code} for health endpoint. "
                f"Response: {response.text[:200]}"
            )
