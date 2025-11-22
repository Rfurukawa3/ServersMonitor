"""Config endpoint."""

from fastapi import APIRouter

from srvmntbackend.core.config import AppConfig, settings

router = APIRouter()


@router.get("/config")
def get_config() -> AppConfig:
    """Get application configuration."""
    return settings.load_config()
