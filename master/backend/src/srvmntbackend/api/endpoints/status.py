"""Status endpoints."""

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
            # Simple check: if latest data is recent enough?
            # For now just return latest data
            result.append(WorkerStatus(name=worker.name, status="online", metrics=latest))
        else:
            result.append(WorkerStatus(name=worker.name, status="unknown", metrics=None))
    return result


@router.get("/history")
async def get_history() -> list[WorkerHistory]:
    """Get history for all workers."""
    config = settings.load_config()
    storage = StorageService()
    result = []

    for worker in config.workers:
        history = await storage.get_history(worker.name)
        result.append(WorkerHistory(name=worker.name, history=history))
    return result
