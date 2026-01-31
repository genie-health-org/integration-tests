# Genie Platform - Integration Tests

Cross-service integration, contract, performance, and end-to-end tests for the Genie platform.

## Structure

```
├── api/              # Per-service API tests (HTTP endpoint validation)
├── config/           # Test configuration (environments, service URLs, test accounts)
├── contracts/        # Contract tests (request/response schema validation)
├── e2e/              # Cross-service end-to-end tests
│   └── multi-agent/  # Multi-agent browser E2E specs (Playwright)
├── payloads/         # Recorded API response payloads (per service)
├── performance/      # Load and performance tests
├── tests/            # Additional test payloads
├── utils/            # Shared test utilities (API client, auth, WebSocket)
├── conftest.py       # Root pytest configuration
├── pyproject.toml    # Python project config
├── pytest.ini        # Pytest settings
└── requirements.txt  # Python dependencies
```

## Test Categories

### API Tests (`api/`)
Per-service HTTP endpoint tests covering CRUD operations, auth flows, and error handling.

### Contract Tests (`contracts/`)
Schema validation tests ensuring API responses match expected structures. Uses recorded payloads in `contracts/payloads/`.

### E2E Tests (`e2e/`)
Cross-service end-to-end flows including data consistency checks, full booking flows, and WebSocket communication.

### Performance Tests (`performance/`)
Load testing for critical paths: WebSocket connections, matching throughput, payment webhooks.

## Prerequisites

- Running Genie platform (all services via docker-compose or K8s)
- Python 3.11+
- Test accounts configured (see `config/test_accounts.py`)

## Running Tests

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest -v

# Run specific category
pytest api/ -v          # API tests
pytest contracts/ -v    # Contract tests
pytest e2e/ -v          # E2E tests
pytest performance/ -v  # Performance tests

# Run tests for a specific service
pytest api/test_gateway.py -v
```
