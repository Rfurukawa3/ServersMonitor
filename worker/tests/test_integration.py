"""Integration tests for API."""

from fastapi.testclient import TestClient


def test_get_info_integration(client: TestClient) -> None:
    """Test get info endpoint with real service."""
    response = client.get("/info")
    assert response.status_code == 200
    data = response.json()

    # Check structure and types
    assert isinstance(data["cpu_name"], str)
    assert isinstance(data["gpu_names"], list)
    assert isinstance(data["total_memory"], int)
    assert data["total_memory"] > 0


def test_get_metrics_integration(client: TestClient) -> None:
    """Test get metrics endpoint with real service."""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()

    # Check structure and types
    assert isinstance(data["timestamp"], str)
    assert isinstance(data["cpu_utilization"], float)
    assert 0 <= data["cpu_utilization"] <= 100

    # Memory
    assert isinstance(data["memory"], dict)
    assert isinstance(data["memory"]["total"], int)
    assert isinstance(data["memory"]["used"], int)
    assert isinstance(data["memory"]["percent"], float)
    assert 0 <= data["memory"]["percent"] <= 100

    # GPU
    assert isinstance(data["gpu"], list)
    for gpu in data["gpu"]:
        assert isinstance(gpu["index"], int)
        assert isinstance(gpu["name"], str)
        assert isinstance(gpu["utilization"], float)
        assert isinstance(gpu["memory"], dict)
        assert isinstance(gpu["memory"]["total"], int)
        assert isinstance(gpu["memory"]["used"], int)
        assert isinstance(gpu["memory"]["percent"], float)
