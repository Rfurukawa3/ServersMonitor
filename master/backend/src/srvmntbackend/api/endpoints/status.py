"""Status endpoints."""

import time
from datetime import datetime

from fastapi import APIRouter

from srvmntbackend.core.config import settings
from srvmntbackend.schemas.api import WorkerHistory, WorkerStatus
from srvmntbackend.services.storage import StorageService

router = APIRouter()


@router.get("/status")
async def get_status() -> list[WorkerStatus]:
    """Get latest status for all workers."""
    config = settings.load_config()
    storage = StorageService()
    result = []

    for worker in config.workers:
        history = await storage.get_history(worker.name)
        if history:
            latest = history[-1]

            # Check if worker is offline
            is_offline = False
            current_time = time.time()

            timestamp_str = latest.get("timestamp")

            if timestamp_str:
                # Parse ISO timestamp to unix timestamp
                dt = datetime.fromisoformat(timestamp_str)
                timestamp = dt.timestamp()

                # If data is older than 2 intervals, consider offline
                if current_time - timestamp > config.interval * 2:
                    is_offline = True

            status = "offline" if is_offline else "online"
            result.append(WorkerStatus(name=worker.name, status=status, metrics=latest))
        else:
            result.append(WorkerStatus(name=worker.name, status="unknown", metrics=None))
    return result


@router.get("/history")
async def get_history(worker_name: str | None = None) -> list[WorkerHistory] | list[dict]:
    """Get history for all workers or a specific worker."""
    config = settings.load_config()
    storage = StorageService()

    if worker_name:
        # If worker_name is provided, return list of metrics directly
        return await storage.get_history(worker_name)

    result = []
    for worker in config.workers:
        history = await storage.get_history(worker.name)
        result.append(WorkerHistory(name=worker.name, history=history))
    return result
