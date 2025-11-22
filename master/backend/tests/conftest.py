"""Test configuration."""

import pytest
from fastapi.testclient import TestClient

from srvmntbackend.main import app


@pytest.fixture
def client() -> TestClient:
    """Get test client."""
    return TestClient(app)
