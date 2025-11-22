"""API tests."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.usefixtures("mock_hardware_service")
def test_get_info(client: TestClient) -> None:
    """Test get info endpoint."""
    response = client.get("/info")
    assert response.status_code == 200
    data = response.json()
    assert data["cpu_name"] == "Mock CPU"
    assert data["gpu_names"] == ["Mock GPU"]
    assert data["total_memory"] == 16000000000


@pytest.mark.usefixtures("mock_hardware_service")
def test_get_metrics(client: TestClient) -> None:
    """Test get metrics endpoint."""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["cpu_utilization"] == 50.0
    assert data["memory"]["percent"] == 50.0
    assert len(data["gpu"]) == 1
    assert data["gpu"][0]["name"] == "Mock GPU"
