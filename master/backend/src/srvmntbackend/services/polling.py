"""Polling service."""

import asyncio
import logging

import httpx

from srvmntbackend.core.config import WorkerConfig, settings
from srvmntbackend.services.storage import StorageService

logger = logging.getLogger(__name__)


class PollingService:
    """Service for polling workers."""

    def __init__(self) -> None:
        """Initialize polling service."""
        self.config = settings.load_config()
        self.storage = StorageService()
        self.running = False

    async def start(self) -> None:
        """Start polling loop."""
        self.running = True
        logger.info("Starting polling service")
        while self.running:
            await self.poll_all()
            await asyncio.sleep(self.config.interval)

    def stop(self) -> None:
        """Stop polling loop."""
        self.running = False
        logger.info("Stopping polling service")

    async def poll_all(self) -> None:
        """Poll all workers."""
        async with httpx.AsyncClient() as client:
            tasks = [self.poll_worker(client, worker) for worker in self.config.workers]
            await asyncio.gather(*tasks)

    async def poll_worker(self, client: httpx.AsyncClient, worker: WorkerConfig) -> None:
        """Poll a single worker."""
        try:
            response = await client.get(f"{worker.url}/metrics", timeout=5.0)
            response.raise_for_status()
            metrics = response.json()
            await self.storage.save_metrics(worker.name, metrics)
            logger.debug("Successfully polled worker: %s", worker.name)
        except httpx.HTTPError as e:
            logger.warning("Could not connect to worker %s: %s", worker.name, e)
        except Exception:
            logger.exception("Failed to poll worker %s", worker.name)
