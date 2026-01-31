"""JWT token utilities for test execution.

Provides helpers for extracting user information from OAuth tokens.
"""
import base64
import json
from typing import Optional


def get_user_id_from_token(token: str) -> Optional[str]:
    """Extract user ID (sub claim) from JWT token.

    Decodes the JWT payload without signature verification
    (suitable for tests where we trust the token source).

    Args:
        token: JWT access token string

    Returns:
        User ID string from 'sub' claim, or None if not found
    """
    try:
        # JWT structure: header.payload.signature
        parts = token.split('.')
        if len(parts) != 3:
            return None

        # Decode the payload (middle part)
        # Add padding if needed
        payload_b64 = parts[1]
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += '=' * padding

        payload_bytes = base64.urlsafe_b64decode(payload_b64)
        payload = json.loads(payload_bytes)

        return payload.get('sub')
    except Exception:
        return None


def get_username_from_token(token: str) -> Optional[str]:
    """Extract username (preferred_username claim) from JWT token.

    Args:
        token: JWT access token string

    Returns:
        Username string, or None if not found
    """
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None

        payload_b64 = parts[1]
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += '=' * padding

        payload_bytes = base64.urlsafe_b64decode(payload_b64)
        payload = json.loads(payload_bytes)

        return payload.get('preferred_username')
    except Exception:
        return None


def get_token_claims(token: str) -> dict:
    """Extract all claims from JWT token.

    Args:
        token: JWT access token string

    Returns:
        Dictionary of all token claims, or empty dict on error
    """
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return {}

        payload_b64 = parts[1]
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += '=' * padding

        payload_bytes = base64.urlsafe_b64decode(payload_b64)
        return json.loads(payload_bytes)
    except Exception:
        return {}
