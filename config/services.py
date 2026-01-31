"""Service endpoint configuration.

Maps service names to their API paths. These paths are appended to the
environment's api_base_url to form complete endpoint URLs.
"""
from .environments import get_config


# Service paths (same for both local and GCP environments)
# All services are behind nginx proxy at the same base URL
SERVICES: dict[str, str] = {
    "gateway": "/api/gateway/v1",
    "matching": "/api/matching/v1",
    "scheduler": "/api/scheduler/v1",
    "consumer": "/api/consumer/v1",
    "provider": "/api/provider/v1",
    "admin": "/api/admin/v1",
    "verification": "/api/verification/v1",
    "notification": "/api/notification/v1",
    "review": "/api/review/v1",
    "insurance": "/api/insurance/v1",
    "payment": "/api/payment/v1",
    "video": "/api/video/v1",
    "loyalty": "/api/loyalty/v1",
}


def get_service_url(service_name: str) -> str:
    """Get full URL for a service.

    Args:
        service_name: Name of the service (e.g., 'gateway', 'admin')

    Returns:
        Full URL including base and path (e.g., 'https://api.genie-care.com/api/gateway/v1')

    Raises:
        KeyError: If service_name is not found
    """
    config = get_config()
    if service_name not in SERVICES:
        raise KeyError(f"Unknown service: {service_name}. Available: {list(SERVICES.keys())}")
    return f"{config.api_base_url}{SERVICES[service_name]}"


def get_websocket_url(user_id: str, is_provider: bool = False) -> str:
    """Get WebSocket URL for a user or provider.

    Args:
        user_id: The user or provider ID
        is_provider: Whether this is a provider connection

    Returns:
        Full WebSocket URL
    """
    config = get_config()
    if is_provider:
        return f"{config.ws_base_url}/ws/provider/{user_id}"
    return f"{config.ws_base_url}/ws/{user_id}"
