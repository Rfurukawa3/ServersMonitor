"""Test polling service."""

import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from srvmntbackend.core.config import settings
from srvmntbackend.services.polling import PollingService


@pytest.fixture(autouse=True)
def setup_test_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Setup test environment."""
    test_data_dir = Path(__file__).parent / "testdata"
    monkeypatch.setenv("SRVMNT_LOGS_DIR", str(test_data_dir / "test_logs"))
    monkeypatch.setattr(settings, "CONFIG_FILE", test_data_dir / "config.json")


@pytest.mark.anyio
async def test_poll_worker_connection_error(caplog: pytest.LogCaptureFixture) -> None:
    """Test poll worker connection error."""
    service = PollingService()

    # Mock client
    client = AsyncMock(spec=httpx.AsyncClient)
    client.get.side_effect = httpx.ConnectError("Connection refused")

    # Mock worker config
    worker = MagicMock()
    worker.name = "test_worker"
    worker.url = "http://test_worker"

    with caplog.at_level(logging.WARNING):
        await service.poll_worker(client, worker)

    # Verify warning log
    assert "Could not connect to worker test_worker" in caplog.text
    # Verify no exception raised (implied by test passing)


@pytest.mark.anyio
async def test_poll_worker_other_error(caplog: pytest.LogCaptureFixture) -> None:
    """Test poll worker other error."""
    service = PollingService()

    # Mock client
    client = AsyncMock(spec=httpx.AsyncClient)
    client.get.side_effect = Exception("Unexpected error")

    # Mock worker config
    worker = MagicMock()
    worker.name = "test_worker"
    worker.url = "http://test_worker"

    with caplog.at_level(logging.ERROR):
        await service.poll_worker(client, worker)

    # Verify exception log
    assert "Failed to poll worker test_worker" in caplog.text
