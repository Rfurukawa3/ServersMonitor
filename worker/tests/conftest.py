"""Test configuration."""

from collections.abc import Generator
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from srvmntworker.api.endpoints import info, metrics
from srvmntworker.main import app
from srvmntworker.services.hardware import HardwareService


@pytest.fixture
def client() -> TestClient:
    """Get test client."""
    return TestClient(app)


@pytest.fixture
def mock_hardware_service() -> Generator[MagicMock, None, None]:
    """Mock hardware service."""
    mock_service = MagicMock(spec=HardwareService)

    # Mock get_system_info
    mock_service.get_system_info.return_value = {
        "cpu_name": "Mock CPU",
        "gpu_names": ["Mock GPU"],
        "total_memory": 16000000000,
    }

    # Mock get_metrics
    mock_service.get_metrics.return_value = {
        "timestamp": "2023-01-01T00:00:00+00:00",
        "cpu_name": "Mock CPU",
        "cpu_utilization": 50.0,
        "memory": {
            "total": 16000000000,
            "used": 8000000000,
            "percent": 50.0,
        },
        "gpu": [
            {
                "index": 0,
                "name": "Mock GPU",
                "utilization": 80.0,
                "memory": {
                    "total": 8000000000,
                    "used": 4000000000,
                    "percent": 50.0,
                },
            }
        ],
    }

    # Patch the dependency override
    app.dependency_overrides[info.get_hardware_service] = lambda: mock_service
    app.dependency_overrides[metrics.get_hardware_service] = lambda: mock_service

    yield mock_service

    # Clean up overrides
    app.dependency_overrides.clear()
