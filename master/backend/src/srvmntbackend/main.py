"""Main application module."""

import asyncio
import contextlib
from collections.abc import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from srvmntbackend.api.api import api_router
from srvmntbackend.core.config import settings
from srvmntbackend.mcp_server import mcp
from srvmntbackend.services.polling import PollingService

# Create MCP ASGI app with path="/" since we'll mount it at /mcp
mcp_app = mcp.http_app(path="/", transport="streamable-http")


@contextlib.asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan events combining FastMCP session manager and background polling."""
    async with mcp_app.lifespan(application):
        polling_service = PollingService()
        # Start polling in background
        task = asyncio.create_task(polling_service.start())
        try:
            yield
        finally:
            polling_service.stop()
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task


app = FastAPI(title="ServersMonitor Master Backend", lifespan=lifespan)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["mcp-session-id"],
)

app.include_router(api_router, prefix="/api")

# Mount MCP Streamable HTTP server
app.mount("/mcp", mcp_app)


def main() -> None:
    """Run the application."""
    uvicorn.run(app, host="0.0.0.0", port=settings.SRVMNT_BACKEND_PORT)  # noqa: S104


if __name__ == "__main__":
    main()
