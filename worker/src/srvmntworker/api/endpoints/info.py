"""Info endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends

from srvmntworker.schemas.hardware import SystemInfo
from srvmntworker.services.hardware import HardwareService

router = APIRouter()


def get_hardware_service() -> HardwareService:
    """Get hardware service instance."""
    return HardwareService()


@router.get("/info")
def get_info(
    service: Annotated[HardwareService, Depends(get_hardware_service)],
) -> SystemInfo:
    """Get system information."""
    return service.get_system_info()
