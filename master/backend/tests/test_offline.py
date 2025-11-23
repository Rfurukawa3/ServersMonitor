"""Test offline detection."""

import time
from datetime import UTC, datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from srvmntbackend.core.config import settings
from srvmntbackend.services.storage import StorageService


@pytest.fixture(autouse=True)
def setup_test_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Setup test environment."""
    test_data_dir = Path(__file__).parent / "testdata"
    monkeypatch.setenv("SRVMNT_LOGS_DIR", str(test_data_dir / "test_logs"))
    monkeypatch.setattr(settings, "CONFIG_FILE", test_data_dir / "config.json")


def test_get_status_offline(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test get status when worker is offline."""

    # Mock StorageService.get_history to return old data
    async def mock_get_history(_self: StorageService, _worker_name: str) -> list[dict]:
        # Create an old timestamp
        old_time = time.time() - 100
        old_dt = datetime.fromtimestamp(old_time, tz=UTC)

        return [
            {
                "timestamp": old_dt.isoformat(),
                "cpu_utilization": 10.0,
                "memory": {"total": 100, "used": 10, "percent": 10},
                "gpu": [],
            }
        ]

    monkeypatch.setattr(StorageService, "get_history", mock_get_history)

    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "workerTest"
    assert data[0]["status"] == "offline"


def test_get_status_online(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test get status when worker is online."""

    # Mock StorageService.get_history to return recent data
    async def mock_get_history(_self: StorageService, _worker_name: str) -> list[dict]:
        # Create a recent timestamp
        recent_time = time.time()
        recent_dt = datetime.fromtimestamp(recent_time, tz=UTC)

        return [
            {
                "timestamp": recent_dt.isoformat(),
                "cpu_utilization": 10.0,
                "memory": {"total": 100, "used": 10, "percent": 10},
                "gpu": [],
            }
        ]

    monkeypatch.setattr(StorageService, "get_history", mock_get_history)

    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "workerTest"
    assert data[0]["status"] == "online"
