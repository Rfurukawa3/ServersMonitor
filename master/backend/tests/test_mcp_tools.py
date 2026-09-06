"""Tests for MCP tools."""

import json
import time
from pathlib import Path

import pytest

from srvmntbackend.core.config import settings
from srvmntbackend.mcp_server.tools import (
    get_server_history,
    get_servers_history,
    get_servers_status,
    list_servers,
)


@pytest.fixture(autouse=True)
def setup_test_env(monkeypatch: pytest.MonkeyPatch):
    """Set up test environment."""
    test_data_dir = Path(__file__).parent / "testdata"
    monkeypatch.setenv("SRVMNT_LOGS_DIR", str(test_data_dir / "test_logs"))
    monkeypatch.setattr(settings, "CONFIG_FILE", test_data_dir / "config.json")


@pytest.mark.anyio
async def test_list_servers():
    """Test list_servers returns all configured servers."""
    result = json.loads(await list_servers())
    assert len(result["servers"]) == 1
    assert result["servers"][0]["name"] == "workerTest"
    assert result["servers"][0]["url"] == "http://workerTest:8125"


@pytest.mark.anyio
async def test_get_servers_status_all(monkeypatch: pytest.MonkeyPatch):
    """Test get_servers_status returns status for all servers."""
    # Mock time to be close to test data timestamps
    monkeypatch.setattr(time, "time", lambda: 1672531250.0)

    result = json.loads(await get_servers_status())
    assert len(result["servers"]) == 1
    server = result["servers"][0]
    assert server["name"] == "workerTest"
    assert server["status"] == "online"
    assert server["metrics"]["cpu_utilization"] == 20.0


@pytest.mark.anyio
async def test_get_servers_status_specific(monkeypatch: pytest.MonkeyPatch):
    """Test get_servers_status with specific server name."""
    monkeypatch.setattr(time, "time", lambda: 1672531250.0)

    result = json.loads(await get_servers_status(server_name="workerTest"))
    assert len(result["servers"]) == 1
    assert result["servers"][0]["name"] == "workerTest"


@pytest.mark.anyio
async def test_get_servers_status_not_found():
    """Test get_servers_status with non-existent server."""
    result = json.loads(await get_servers_status(server_name="nonexistent"))
    assert "error" in result


@pytest.mark.anyio
async def test_get_server_history():
    """Test get_server_history returns history for a server."""
    result = json.loads(await get_server_history(server_name="workerTest"))
    assert result["server_name"] == "workerTest"
    assert len(result["history"]) == 2


@pytest.mark.anyio
async def test_get_server_history_not_found():
    """Test get_server_history with non-existent server."""
    result = json.loads(await get_server_history(server_name="nonexistent"))
    assert "error" in result


@pytest.mark.anyio
async def test_get_server_history_with_limit():
    """Test get_server_history with limit parameter."""
    result = json.loads(await get_server_history(server_name="workerTest", limit=1))
    assert len(result["history"]) == 1
    # Should return the latest record
    assert result["history"][0]["cpu_utilization"] == 20.0


@pytest.mark.anyio
async def test_get_server_history_with_metrics_filter():
    """Test get_server_history with metrics filter."""
    result = json.loads(await get_server_history(server_name="workerTest", metrics=["cpu"]))
    assert len(result["history"]) == 2
    for record in result["history"]:
        assert "cpu_utilization" in record
        assert "timestamp" in record
        assert "memory_percent" not in record
        assert "gpu" not in record


@pytest.mark.anyio
async def test_get_server_history_with_since():
    """Test get_server_history with since filter."""
    result = json.loads(
        await get_server_history(
            server_name="workerTest",
            since="2023-01-01T00:00:30+00:00",
        )
    )
    assert len(result["history"]) == 1
    assert result["history"][0]["timestamp"] == "2023-01-01T00:00:45+00:00"


@pytest.mark.anyio
async def test_get_server_history_with_until():
    """Test get_server_history with until filter."""
    result = json.loads(
        await get_server_history(
            server_name="workerTest",
            until="2023-01-01T00:00:00+00:00",
        )
    )
    assert len(result["history"]) == 1
    assert result["history"][0]["timestamp"] == "2023-01-01T00:00:00+00:00"


@pytest.mark.anyio
async def test_get_servers_history():
    """Test get_servers_history returns history for all servers."""
    result = json.loads(await get_servers_history())
    assert len(result["servers"]) == 1
    assert result["servers"][0]["server_name"] == "workerTest"
    assert len(result["servers"][0]["history"]) == 2


@pytest.mark.anyio
async def test_get_servers_history_with_limit():
    """Test get_servers_history with limit."""
    result = json.loads(await get_servers_history(limit=1))
    assert len(result["servers"][0]["history"]) == 1


@pytest.mark.anyio
async def test_get_servers_history_with_metrics():
    """Test get_servers_history with metrics filter."""
    result = json.loads(await get_servers_history(metrics=["memory"]))
    for server in result["servers"]:
        for record in server["history"]:
            assert "memory_percent" in record
            assert "timestamp" in record
            assert "cpu_utilization" not in record
