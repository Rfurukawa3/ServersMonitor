"""Storage service."""

import json
import os
from pathlib import Path

import aiofiles

from srvmntbackend.core.config import settings


class StorageService:
    """Service for storing and retrieving metrics."""

    def __init__(self) -> None:
        """Initialize storage service."""
        self.logs_dir = Path(os.getenv("SRVMNT_LOGS_DIR", "logs"))
        self.logs_dir.mkdir(exist_ok=True)
        self.config = settings.load_config()

    async def save_metrics(self, worker_name: str, metrics: dict) -> None:
        """Save metrics for a worker."""
        file_path = self.logs_dir / f"{worker_name}.json"

        history = []
        if file_path.exists():
            async with aiofiles.open(file_path) as f:
                content = await f.read()
                if content:
                    try:
                        history = json.loads(content)
                    except json.JSONDecodeError:
                        history = []

        history.append(metrics)

        # Limit history size
        if len(history) > self.config.save_num:
            history = history[-self.config.save_num :]

        async with aiofiles.open(file_path, mode="w") as f:
            await f.write(json.dumps(history, indent=2, separators=(",", ":")))

    async def get_history(self, worker_name: str) -> list[dict]:
        """Get metrics history for a worker."""
        file_path = self.logs_dir / f"{worker_name}.json"
        if not file_path.exists():
            return []

        async with aiofiles.open(file_path) as f:
            content = await f.read()
            if not content:
                return []
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return []
