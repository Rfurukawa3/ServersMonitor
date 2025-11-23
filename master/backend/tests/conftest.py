"""Test configuration."""

import pytest
from fastapi.testclient import TestClient

from srvmntbackend.main import app


@pytest.fixture
def client() -> TestClient:
    """Get test client."""
    return TestClient(app)


@pytest.fixture
def anyio_backend() -> str:
    """Use asyncio backend for anyio."""
    return "asyncio"
