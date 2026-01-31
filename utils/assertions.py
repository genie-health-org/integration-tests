"""Custom assertions for API testing.

Provides convenience functions for common assertion patterns
when testing HTTP responses and JSON structures.
"""
from typing import Any, Optional
import httpx


def assert_success_response(
    response: httpx.Response,
    expected_status: int = 200,
    message: Optional[str] = None,
) -> dict:
    """Assert response is successful and return JSON body.

    Args:
        response: HTTP response to check
        expected_status: Expected status code (default 200)
        message: Optional message to include in assertion error

    Returns:
        Response body as dict

    Raises:
        AssertionError: If status code doesn't match or response isn't JSON
    """
    msg = message or f"Expected {expected_status}, got {response.status_code}"
    if response.status_code != expected_status:
        try:
            body = response.json()
        except Exception:
            body = response.text[:500]
        raise AssertionError(f"{msg}. Response: {body}")

    try:
        return response.json()
    except Exception as e:
        raise AssertionError(f"Response is not valid JSON: {e}")


def assert_error_response(
    response: httpx.Response,
    expected_status: int,
    expected_detail: Optional[str] = None,
) -> dict:
    """Assert response is an error with expected status.

    Args:
        response: HTTP response to check
        expected_status: Expected error status code
        expected_detail: Optional substring to check in error detail

    Returns:
        Response body as dict

    Raises:
        AssertionError: If status or detail doesn't match
    """
    assert response.status_code == expected_status, (
        f"Expected {expected_status}, got {response.status_code}"
    )

    try:
        body = response.json()
    except Exception:
        return {"text": response.text}

    if expected_detail:
        detail = body.get("detail", str(body))
        assert expected_detail.lower() in str(detail).lower(), (
            f"Expected '{expected_detail}' in error detail, got: {detail}"
        )

    return body


def assert_json_structure(
    data: dict,
    required_keys: list[str],
    optional_keys: Optional[list[str]] = None,
) -> None:
    """Assert a JSON object has required keys.

    Args:
        data: Dictionary to check
        required_keys: Keys that must be present
        optional_keys: Keys that may be present (for documentation)

    Raises:
        AssertionError: If any required key is missing
    """
    missing = [key for key in required_keys if key not in data]
    if missing:
        raise AssertionError(
            f"Missing required keys: {missing}. Present keys: {list(data.keys())}"
        )


def assert_list_response(
    response: httpx.Response,
    min_items: int = 0,
    max_items: Optional[int] = None,
) -> list:
    """Assert response is a list with expected item count.

    Args:
        response: HTTP response to check
        min_items: Minimum number of items expected
        max_items: Maximum number of items expected (optional)

    Returns:
        Response body as list

    Raises:
        AssertionError: If response isn't a list or count is wrong
    """
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    try:
        data = response.json()
    except Exception as e:
        raise AssertionError(f"Response is not valid JSON: {e}")

    assert isinstance(data, list), f"Expected list, got {type(data).__name__}"

    if len(data) < min_items:
        raise AssertionError(f"Expected at least {min_items} items, got {len(data)}")

    if max_items is not None and len(data) > max_items:
        raise AssertionError(f"Expected at most {max_items} items, got {len(data)}")

    return data


def assert_paginated_response(
    response: httpx.Response,
    expected_keys: list[str] = None,
) -> dict:
    """Assert response follows pagination structure.

    Common pagination structure:
    {
        "items": [...],
        "total": 100,
        "page": 1,
        "page_size": 20
    }

    Args:
        response: HTTP response to check
        expected_keys: Keys expected in paginated response

    Returns:
        Response body as dict
    """
    if expected_keys is None:
        expected_keys = ["items", "total"]

    body = assert_success_response(response)
    assert_json_structure(body, expected_keys)
    assert isinstance(body.get("items"), list), "items should be a list"

    return body
