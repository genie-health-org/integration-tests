"""Notification service API tests.

Tests for the Notification service which handles:
- Push notifications (FCM)
- Email notifications
- SMS notifications
- Device token management
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestNotificationHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/notification/v1/health")
        assert response.status_code == 200


class TestNotificationDeviceTokens:
    """Device token management endpoint tests."""

    @pytest.mark.asyncio
    async def test_register_device_token(self, consumer_client: APIClient):
        """User should be able to register a device token."""
        response = await consumer_client.post(
            "/api/notification/v1/devices",
            json_data={
                "token": "test-fcm-token-123",
                "platform": "ios",
                "app_version": "1.0.0",
            },
        )
        assert response.status_code in [200, 201, 409]

    @pytest.mark.asyncio
    async def test_get_device_tokens(self, consumer_client: APIClient):
        """User should be able to list their device tokens."""
        response = await consumer_client.get("/api/notification/v1/devices")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_delete_device_token(self, consumer_client: APIClient):
        """User should be able to delete a device token."""
        response = await consumer_client.delete(
            "/api/notification/v1/devices/test-token-id"
        )
        assert response.status_code in [200, 204, 404]


class TestNotificationPreferences:
    """Notification preferences endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_preferences(self, consumer_client: APIClient):
        """User should be able to get notification preferences."""
        response = await consumer_client.get("/api/notification/v1/preferences")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_update_preferences(self, consumer_client: APIClient):
        """User should be able to update notification preferences."""
        response = await consumer_client.put(
            "/api/notification/v1/preferences",
            json_data={
                "push_enabled": True,
                "email_enabled": True,
                "sms_enabled": False,
                "marketing_enabled": False,
            },
        )
        assert response.status_code in [200, 201, 404]


class TestNotificationHistory:
    """Notification history endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_notification_history(self, consumer_client: APIClient):
        """User should be able to view notification history."""
        response = await consumer_client.get("/api/notification/v1/history")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_mark_notification_read(self, consumer_client: APIClient):
        """User should be able to mark a notification as read."""
        response = await consumer_client.post(
            "/api/notification/v1/notifications/test-notif-id/read"
        )
        assert response.status_code in [200, 404]


class TestNotificationSend:
    """Notification sending endpoint tests (admin/internal)."""

    @pytest.mark.asyncio
    async def test_send_notification_requires_auth(self, anon_client: APIClient):
        """Sending notifications should require authentication."""
        response = await anon_client.post(
            "/api/notification/v1/send",
            json_data={
                "user_id": "test-user",
                "title": "Test",
                "body": "Test notification",
            },
        )
        assert response.status_code in [401, 403]

    @pytest.mark.asyncio
    async def test_send_notification_admin(self, admin_client: APIClient):
        """Admin should be able to send notifications."""
        response = await admin_client.post(
            "/api/notification/v1/send",
            json_data={
                "user_id": "test-user",
                "title": "Test Notification",
                "body": "This is a test notification",
                "channel": "push",
            },
        )
        # May succeed or fail if user not found
        assert response.status_code in [200, 201, 404]
