"""API router configuration."""

from fastapi import APIRouter

from srvmntbackend.api.endpoints import config, status

api_router = APIRouter()
api_router.include_router(status.router, tags=["status"])
api_router.include_router(config.router, tags=["config"])
