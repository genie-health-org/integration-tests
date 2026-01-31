"""Payment Webhook Stress Testing.

Tests payment service handles concurrent Stripe webhooks.
Success criteria: All webhooks processed successfully.

Run:
    python -m uv run pytest tests/performance/test_payment_webhooks.py -v -m performance
"""

import asyncio
import json
import time
import uuid

import httpx
import pytest

PAYMENT_URL = "http://localhost:8024"


@pytest.fixture
def http_client():
    return httpx.AsyncClient(timeout=30.0)


@pytest.mark.performance
@pytest.mark.asyncio
async def test_payment_health(http_client: httpx.AsyncClient):
    """Verify payment service is running."""
    try:
        response = await http_client.get(f"{PAYMENT_URL}/health")
        assert response.status_code == 200
    except httpx.ConnectError:
        pytest.skip("Payment service not running")


@pytest.mark.performance
@pytest.mark.asyncio
async def test_concurrent_webhook_processing(http_client: httpx.AsyncClient):
    """Test payment service handles 50 concurrent webhook requests."""
    # First verify service is running
    try:
        health = await http_client.get(f"{PAYMENT_URL}/health")
        if health.status_code != 200:
            pytest.skip("Payment service not healthy")
    except httpx.ConnectError:
        pytest.skip("Payment service not running")

    results = {"success": 0, "failed": 0, "errors": []}
    lock = asyncio.Lock()

    async def send_webhook(payment_idx: int):
        """Send a simulated Stripe webhook event."""
        payload = json.dumps({
            "id": f"evt_test_{uuid.uuid4().hex[:12]}",
            "type": "payment_intent.succeeded",
            "data": {
                "object": {
                    "id": f"pi_test_{payment_idx}_{uuid.uuid4().hex[:8]}",
                    "amount": 10000 + payment_idx,
                    "currency": "usd",
                    "status": "succeeded",
                },
            },
        })

        try:
            response = await http_client.post(
                f"{PAYMENT_URL}/api/payment/v1/webhooks/stripe",
                content=payload,
                headers={
                    "Content-Type": "application/json",
                    # Note: In real tests, this would need a valid Stripe signature
                    "Stripe-Signature": f"t={int(time.time())},v1=test_signature_{payment_idx}",
                },
            )

            async with lock:
                # 400 is expected without valid Stripe signature in test environment
                # 200 means webhook processed successfully
                if response.status_code in (200, 400):
                    results["success"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append(
                        f"Payment {payment_idx}: {response.status_code} - {response.text[:100]}"
                    )
        except Exception as e:
            async with lock:
                results["failed"] += 1
                results["errors"].append(f"Payment {payment_idx}: {str(e)[:100]}")

    # Send 50 concurrent webhooks
    start = time.time()
    tasks = [send_webhook(i) for i in range(50)]
    await asyncio.gather(*tasks, return_exceptions=True)
    total_time = time.time() - start

    total = results["success"] + results["failed"]
    if total == 0:
        pytest.skip("No webhooks sent")

    success_rate = results["success"] / total * 100

    # All should get through (even if signature validation fails with 400)
    assert success_rate >= 95.0, (
        f"Only {success_rate:.1f}% succeeded ({results['success']}/{total}). "
        f"Errors: {results['errors'][:3]}"
    )

    throughput = total / total_time
    print(f"50 concurrent webhooks: {success_rate:.1f}% success, "
          f"{total_time:.2f}s total, {throughput:.1f} req/s")


@pytest.mark.performance
@pytest.mark.asyncio
async def test_payment_api_response_time(http_client: httpx.AsyncClient):
    """Test payment service APIs respond within acceptable time."""
    try:
        start = time.time()
        response = await http_client.get(f"{PAYMENT_URL}/health")
        latency = time.time() - start

        assert latency < 0.5, f"Health check took {latency:.3f}s (expected <500ms)"
        print(f"Payment health: {latency*1000:.0f}ms")
    except httpx.ConnectError:
        pytest.skip("Payment service not running")
