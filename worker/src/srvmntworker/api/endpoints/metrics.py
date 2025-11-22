"""Metrics endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends

from srvmntworker.schemas.hardware import SystemMetrics
from srvmntworker.services.hardware import HardwareService

router = APIRouter()


def get_hardware_service() -> HardwareService:
    """Get hardware service instance."""
    return HardwareService()


@router.get("/metrics")
def get_metrics(
    service: Annotated[HardwareService, Depends(get_hardware_service)],
) -> SystemMetrics:
    """Get system metrics."""
    return service.get_metrics()
