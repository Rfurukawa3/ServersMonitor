"""API schemas."""

from pydantic import BaseModel


class WorkerStatus(BaseModel):
    """Worker status."""

    name: str
    status: str  # "online" or "offline" (or "unknown")
    metrics: dict | None


class WorkerHistory(BaseModel):
    """Worker history."""

    name: str
    history: list[dict]
