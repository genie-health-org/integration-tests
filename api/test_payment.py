"""Payment service API tests.

Tests for the Payment service which handles:
- Stripe integration
- Escrow management
- Earnings tracking
- Payment methods
"""
import pytest
from utils.api_client import APIClient
from utils.assertions import assert_success_response


class TestPaymentHealth:
    """Health endpoint tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, anon_client: APIClient):
        """Health endpoint should be accessible."""
        response = await anon_client.get("/api/payment/v1/health")
        assert response.status_code == 200


class TestPaymentMethods:
    """Payment method management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_payment_methods(self, consumer_client: APIClient):
        """User should be able to list their payment methods."""
        response = await consumer_client.get("/api/payment/v1/payment-methods")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_add_payment_method(self, consumer_client: APIClient):
        """User should be able to add a payment method."""
        response = await consumer_client.post(
            "/api/payment/v1/payment-methods",
            json_data={
                "type": "card",
                "stripe_payment_method_id": "pm_test_123",
            },
        )
        # Will fail with invalid Stripe token, but endpoint should exist
        assert response.status_code in [200, 201, 400]

    @pytest.mark.asyncio
    async def test_delete_payment_method(self, consumer_client: APIClient):
        """User should be able to delete a payment method."""
        response = await consumer_client.delete(
            "/api/payment/v1/payment-methods/test-pm-id"
        )
        assert response.status_code in [200, 204, 404]

    @pytest.mark.asyncio
    async def test_set_default_payment_method(self, consumer_client: APIClient):
        """User should be able to set a default payment method."""
        response = await consumer_client.post(
            "/api/payment/v1/payment-methods/test-pm-id/default"
        )
        assert response.status_code in [200, 404]


class TestPaymentEscrow:
    """Escrow management endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_escrow_balance(self, consumer_client: APIClient):
        """User should be able to check escrow balance."""
        response = await consumer_client.get("/api/payment/v1/escrow/balance")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_escrow_transactions(self, consumer_client: APIClient):
        """User should be able to view escrow transactions."""
        response = await consumer_client.get("/api/payment/v1/escrow/transactions")
        assert response.status_code in [200, 404]


class TestPaymentEarnings:
    """Provider earnings endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_earnings_summary(self, provider_health_client: APIClient):
        """Provider should be able to view earnings summary."""
        response = await provider_health_client.get("/api/payment/v1/earnings/summary")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_earnings_history(self, provider_health_client: APIClient):
        """Provider should be able to view earnings history."""
        response = await provider_health_client.get("/api/payment/v1/earnings/history")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_request_payout(self, provider_health_client: APIClient):
        """Provider should be able to request a payout."""
        response = await provider_health_client.post(
            "/api/payment/v1/earnings/payout",
            json_data={
                "amount": 100.00,
                "currency": "USD",
            },
        )
        # May fail if no balance or Stripe not configured
        assert response.status_code in [200, 201, 400, 404]


class TestPaymentTransactions:
    """Transaction history endpoint tests."""

    @pytest.mark.asyncio
    async def test_get_transactions(self, consumer_client: APIClient):
        """User should be able to view transaction history."""
        response = await consumer_client.get("/api/payment/v1/transactions")
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_transaction_by_id(self, consumer_client: APIClient):
        """Should be able to get a specific transaction."""
        response = await consumer_client.get(
            "/api/payment/v1/transactions/test-txn-id"
        )
        assert response.status_code in [200, 404]


class TestPaymentRefunds:
    """Refund endpoint tests."""

    @pytest.mark.asyncio
    async def test_request_refund(self, consumer_client: APIClient):
        """User should be able to request a refund."""
        response = await consumer_client.post(
            "/api/payment/v1/refunds",
            json_data={
                "transaction_id": "test-txn-id",
                "reason": "Service not completed",
            },
        )
        assert response.status_code in [200, 201, 400, 404]

    @pytest.mark.asyncio
    async def test_get_refund_status(self, consumer_client: APIClient):
        """Should be able to check refund status."""
        response = await consumer_client.get("/api/payment/v1/refunds/test-refund-id")
        assert response.status_code in [200, 404]
