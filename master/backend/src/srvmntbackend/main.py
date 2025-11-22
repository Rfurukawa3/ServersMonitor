"""Main application module."""

import asyncio
import contextlib
from collections.abc import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from srvmntbackend.api.api import api_router
from srvmntbackend.core.config import settings
from srvmntbackend.services.polling import PollingService


@contextlib.asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan events."""
    polling_service = PollingService()
    # Start polling in background
    task = asyncio.create_task(polling_service.start())
    yield
    polling_service.stop()
    await task


app = FastAPI(title="ServersMonitor Master Backend", lifespan=lifespan)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


def main() -> None:
    """Run the application."""
    uvicorn.run(app, host="0.0.0.0", port=settings.SRVMNT_BACKEND_PORT)  # noqa: S104


if __name__ == "__main__":
    main()
