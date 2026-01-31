"""WebSocket Load Testing.

Tests Gateway handles 100 concurrent consumer WebSocket connections.
Success criteria: >=99% success rate, <500ms avg latency.

Run:
    python -m uv run pytest tests/performance/test_websocket_load.py -v -m performance
"""

import asyncio
import json
import time

import pytest
import websockets

GATEWAY_WS_URL = "ws://localhost:8001/ws"


@pytest.mark.performance
@pytest.mark.asyncio
async def test_100_concurrent_websocket_connections():
    """Test Gateway handles 100 concurrent consumer connections."""
    results = {"success": 0, "failed": 0, "latencies": []}
    lock = asyncio.Lock()

    async def connect_and_ping(user_id: str):
        try:
            start = time.time()
            uri = f"{GATEWAY_WS_URL}/{user_id}"
            async with websockets.connect(uri, close_timeout=5) as ws:
                # Send auth
                await ws.send(json.dumps({
                    "type": "auth",
                    "token": "test-token",
                    "user_id": user_id,
                }))

                # Wait for auth response
                response = await asyncio.wait_for(ws.recv(), timeout=10.0)
                data = json.loads(response)
                latency = time.time() - start

                async with lock:
                    if data.get("type") in ("auth_success", "connection_established", "welcome"):
                        results["success"] += 1
                        results["latencies"].append(latency)
                    else:
                        results["failed"] += 1

        except Exception as e:
            async with lock:
                results["failed"] += 1
            print(f"Connection {user_id} failed: {e}")

    # Create 100 concurrent connections
    tasks = [connect_and_ping(f"load_test_user_{i}") for i in range(100)]
    await asyncio.gather(*tasks, return_exceptions=True)

    # Verify success rate
    total = results["success"] + results["failed"]
    if total == 0:
        pytest.skip("Gateway service not running")

    success_rate = results["success"] / total * 100
    assert success_rate >= 99.0, f"Only {success_rate:.1f}% succeeded (expected >=99%)"

    # Verify latency
    if results["latencies"]:
        avg_latency = sum(results["latencies"]) / len(results["latencies"])
        sorted_latencies = sorted(results["latencies"])
        p95_index = int(len(sorted_latencies) * 0.95)
        p95_latency = sorted_latencies[min(p95_index, len(sorted_latencies) - 1)]

        assert avg_latency < 0.5, f"Avg latency {avg_latency:.3f}s (expected <500ms)"
        assert p95_latency < 1.0, f"P95 latency {p95_latency:.3f}s (expected <1s)"

        print(f"100 WebSocket connections: {success_rate:.1f}% success, "
              f"avg={avg_latency*1000:.0f}ms, p95={p95_latency*1000:.0f}ms")


@pytest.mark.performance
@pytest.mark.asyncio
async def test_50_concurrent_with_messages():
    """Test 50 connections each sending a message."""
    results = {"success": 0, "failed": 0, "msg_latencies": []}
    lock = asyncio.Lock()

    async def connect_and_send(user_id: str):
        try:
            uri = f"{GATEWAY_WS_URL}/{user_id}"
            async with websockets.connect(uri, close_timeout=5) as ws:
                # Auth
                await ws.send(json.dumps({
                    "type": "auth",
                    "token": "test-token",
                    "user_id": user_id,
                }))
                await asyncio.wait_for(ws.recv(), timeout=10.0)

                # Send chat message and measure response time
                start = time.time()
                await ws.send(json.dumps({
                    "type": "chat_message",
                    "content": "Hello",
                    "user_id": user_id,
                }))

                # Wait for any response
                response = await asyncio.wait_for(ws.recv(), timeout=15.0)
                msg_latency = time.time() - start

                async with lock:
                    results["success"] += 1
                    results["msg_latencies"].append(msg_latency)

        except Exception as e:
            async with lock:
                results["failed"] += 1

    tasks = [connect_and_send(f"msg_test_user_{i}") for i in range(50)]
    await asyncio.gather(*tasks, return_exceptions=True)

    total = results["success"] + results["failed"]
    if total == 0:
        pytest.skip("Gateway service not running")

    success_rate = results["success"] / total * 100
    assert success_rate >= 95.0, f"Only {success_rate:.1f}% succeeded (expected >=95%)"

    if results["msg_latencies"]:
        avg = sum(results["msg_latencies"]) / len(results["msg_latencies"])
        print(f"50 connections with messages: {success_rate:.1f}% success, avg msg latency={avg*1000:.0f}ms")
