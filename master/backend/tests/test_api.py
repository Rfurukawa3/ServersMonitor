"""API tests."""

import json
import os
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from srvmntbackend.core.config import settings
from srvmntbackend.main import app


@pytest.fixture(autouse=True)
def setup_test_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Setup test environment."""
    # Set logs dir to test data
    test_data_dir = Path(__file__).parent / "testdata"
    monkeypatch.setenv("SRVMNT_LOGS_DIR", str(test_data_dir / "test_logs"))

    # Update config file path
    # Since settings is a singleton initialized at import time, we need to update the attribute directly
    # or reload the config if the app logic allows.
    # Here we update the CONFIG_FILE attribute which is used by load_config()
    monkeypatch.setattr(settings, "CONFIG_FILE", test_data_dir / "config.json")


def test_get_config(client: TestClient) -> None:
    """Test get config endpoint."""
    response = client.get("/api/config")
    assert response.status_code == 200
    data = response.json()
    assert len(data["workers"]) == 1
    assert data["workers"][0]["name"] == "workerTest"
    assert data["workers"][0]["url"] == "http://workerTest:8125"
    assert data["interval"] == 10
    assert data["save_num"] == 100


def test_get_status(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test get status endpoint."""
    # Mock time.time to be close to the timestamp in test data (2023-01-01T00:00:45+00:00)
    # 2023-01-01T00:00:45+00:00 is 1672531245
    monkeypatch.setattr(time, "time", lambda: 1672531250.0)

    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "workerTest"
    # Status might be unknown if polling hasn't run, but we are testing static file read here
    # The endpoint reads from storage, which reads from file.
    # Our dummy file has data, so it should be online
    assert data[0]["status"] == "online"
    assert data[0]["name"] == "workerTest"
    assert data[0]["metrics"]["timestamp"] == "2023-01-01T00:00:45+00:00"
    assert data[0]["metrics"]["cpu_utilization"] == 20.0
    assert data[0]["metrics"]["memory"]["total"] == 16000000000
    assert data[0]["metrics"]["memory"]["used"] == 4000000000
    assert data[0]["metrics"]["memory"]["percent"] == 25.0
    assert len(data[0]["metrics"]["gpu"]) == 1
    assert data[0]["metrics"]["gpu"][0]["index"] == 0
    assert data[0]["metrics"]["gpu"][0]["name"] == "NVIDIA GeForce RTX 3090"
    assert data[0]["metrics"]["gpu"][0]["utilization"] == 85
    assert data[0]["metrics"]["gpu"][0]["memory"]["total"] == 24000000000
    assert data[0]["metrics"]["gpu"][0]["memory"]["used"] == 12000000000
    assert data[0]["metrics"]["gpu"][0]["memory"]["percent"] == 50


def test_get_history(client: TestClient) -> None:
    """Test get history endpoint."""
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "workerTest"
    assert len(data[0]["history"]) == 2
    assert data[0]["history"][0]["timestamp"] == "2023-01-01T00:00:00+00:00"
    assert data[0]["history"][1]["timestamp"] == "2023-01-01T00:00:45+00:00"
    assert data[0]["history"][0]["cpu_utilization"] == 10.0
    assert data[0]["history"][1]["cpu_utilization"] == 20.0


def test_get_history_specific_worker(client: TestClient) -> None:
    """Test get history for specific worker."""
    response = client.get("/api/history?worker_name=workerTest")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["timestamp"] == "2023-01-01T00:00:00+00:00"
    assert data[0]["cpu_utilization"] == 10.0


def test_mcp_initialize() -> None:
    """Test MCP endpoint initialization."""
    with TestClient(app) as test_client:
        response = test_client.post(
            "/mcp",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "test-client", "version": "1.0.0"},
                },
            },
        )
        assert response.status_code == 200
        # Streamable HTTP returns SSE lines
        data_line = next(line for line in response.text.splitlines() if line.startswith("data: "))
        data = json.loads(data_line.removeprefix("data: "))
        assert data["jsonrpc"] == "2.0"
        assert data["id"] == 1
        assert "result" in data
        assert data["result"]["serverInfo"]["name"] == "ServersMonitor"


