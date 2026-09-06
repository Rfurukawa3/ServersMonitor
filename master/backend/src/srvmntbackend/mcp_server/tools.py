"""MCP tool definitions for ServersMonitor."""

import json
import time
from datetime import datetime

from srvmntbackend.core.config import settings
from srvmntbackend.mcp_server import mcp
from srvmntbackend.mcp_server.filters import apply_limit, filter_by_time_range, filter_metrics
from srvmntbackend.services.storage import StorageService


@mcp.tool()
async def list_servers() -> str:
    """Get the list of monitored servers (name and URL)."""
    config = settings.load_config()
    servers = [{"name": w.name, "url": w.url} for w in config.workers]
    return json.dumps({"servers": servers}, ensure_ascii=False)


@mcp.tool()
async def get_servers_status(server_name: str | None = None) -> str:
    """Get the latest status (online/offline and latest metrics) of servers.

    Args:
        server_name: If specified, return only the status of this server.
            If omitted, return all servers.
    """
    config = settings.load_config()
    storage = StorageService()

    workers = config.workers
    if server_name:
        workers = [w for w in workers if w.name == server_name]
        if not workers:
            return json.dumps(
                {"error": f"Server '{server_name}' not found"},
                ensure_ascii=False,
            )

    result = []
    for worker in workers:
        history = await storage.get_history(worker.name)
        if history:
            latest = history[-1]

            # Check if worker is offline
            is_offline = False
            current_time = time.time()
            timestamp_str = latest.get("timestamp")

            if timestamp_str:
                dt = datetime.fromisoformat(timestamp_str)
                timestamp = dt.timestamp()
                # If data is older than 2 intervals, consider offline
                if current_time - timestamp > config.interval * 2:
                    is_offline = True

            status = "offline" if is_offline else "online"
            result.append({"name": worker.name, "status": status, "metrics": latest})
        else:
            result.append({"name": worker.name, "status": "unknown", "metrics": None})

    return json.dumps({"servers": result}, ensure_ascii=False)


@mcp.tool()
async def get_server_history(
    server_name: str,
    metrics: list[str] | None = None,
    limit: int | None = None,
    since: str | None = None,
    until: str | None = None,
) -> str:
    """Get metrics history for a specific server.

    Args:
        server_name: Target server name.
        metrics: Filter metrics to retrieve.
            Choose from "cpu", "memory", "gpu", "vram".
            If omitted, all metrics are returned.
        limit: Maximum number of latest records to return.
            If omitted, all records are returned.
        since: ISO 8601 datetime string. Only records at or after this time are returned.
        until: ISO 8601 datetime string. Only records at or before this time are returned.
    """
    config = settings.load_config()
    worker_names = [w.name for w in config.workers]

    if server_name not in worker_names:
        return json.dumps(
            {"error": f"Server '{server_name}' not found"},
            ensure_ascii=False,
        )

    storage = StorageService()
    history = await storage.get_history(server_name)

    # Apply time range filter
    history = filter_by_time_range(history, since=since, until=until)

    # Apply limit
    history = apply_limit(history, limit)

    # Apply metrics filter
    filtered_history = [filter_metrics(record, metrics) for record in history]

    return json.dumps(
        {"server_name": server_name, "history": filtered_history},
        ensure_ascii=False,
    )


@mcp.tool()
async def get_servers_history(
    metrics: list[str] | None = None,
    limit: int | None = None,
    since: str | None = None,
    until: str | None = None,
) -> str:
    """Get metrics history for all servers at once.

    Args:
        metrics: Filter metrics to retrieve.
            Choose from "cpu", "memory", "gpu", "vram".
            If omitted, all metrics are returned.
        limit: Maximum number of latest records per server to return.
            If omitted, all records are returned.
        since: ISO 8601 datetime string. Only records at or after this time are returned.
        until: ISO 8601 datetime string. Only records at or before this time are returned.
    """
    config = settings.load_config()
    storage = StorageService()

    servers = []
    for worker in config.workers:
        history = await storage.get_history(worker.name)

        # Apply time range filter
        history = filter_by_time_range(history, since=since, until=until)

        # Apply limit
        history = apply_limit(history, limit)

        # Apply metrics filter
        filtered_history = [filter_metrics(record, metrics) for record in history]

        servers.append({"server_name": worker.name, "history": filtered_history})

    return json.dumps({"servers": servers}, ensure_ascii=False)
