"""API router configuration."""

from fastapi import APIRouter

from srvmntworker.api.endpoints import info, metrics

api_router = APIRouter()
api_router.include_router(info.router, tags=["info"])
api_router.include_router(metrics.router, tags=["metrics"])
