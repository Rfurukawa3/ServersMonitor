"""Main application module."""

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from srvmntworker.api.api import api_router
from srvmntworker.core.config import settings

app = FastAPI(title="ServersMonitor Worker")

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


def main() -> None:
    """Run the application."""
    uvicorn.run(app, host="0.0.0.0", port=settings.SRVMNT_WORKER_PORT)  # noqa: S104


if __name__ == "__main__":
    main()
