"""Metrics filtering and time range utilities for MCP tools."""

from datetime import datetime


def _extract_cpu(record: dict, result: dict) -> None:
    """Extract CPU metrics from a record.

    Args:
        record: Source metrics record.
        result: Target dict to populate.
    """
    if "cpu_utilization" in record:
        result["cpu_utilization"] = record["cpu_utilization"]


def _extract_memory(record: dict, result: dict) -> None:
    """Extract memory metrics from a record.

    Args:
        record: Source metrics record.
        result: Target dict to populate.
    """
    memory = record.get("memory")
    if memory:
        result["memory_percent"] = memory.get("percent")
        result["memory_used"] = memory.get("used")
        result["memory_total"] = memory.get("total")


def _ensure_gpu_entries(result: dict, gpu_list: list[dict]) -> list[dict]:
    """Ensure GPU entries exist in the result dict.

    Args:
        result: Target dict to populate.
        gpu_list: Source GPU list for sizing.

    Returns:
        The GPU entries list from the result dict.
    """
    if "gpu" not in result:
        result["gpu"] = [{"index": gpu.get("index", i)} for i, gpu in enumerate(gpu_list)]
    return result["gpu"]


def _extract_gpu_utilization(gpu_entries: list[dict], gpu_list: list[dict]) -> None:
    """Extract GPU utilization metrics.

    Args:
        gpu_entries: Target GPU entries list.
        gpu_list: Source GPU data list.
    """
    for i, gpu in enumerate(gpu_list):
        if i < len(gpu_entries):
            gpu_entries[i]["utilization"] = gpu.get("utilization")


def _extract_vram(gpu_entries: list[dict], gpu_list: list[dict]) -> None:
    """Extract VRAM metrics.

    Args:
        gpu_entries: Target GPU entries list.
        gpu_list: Source GPU data list.
    """
    for i, gpu in enumerate(gpu_list):
        if i < len(gpu_entries):
            gpu_memory = gpu.get("memory", {})
            gpu_entries[i]["memory_percent"] = gpu_memory.get("percent")
            gpu_entries[i]["memory_used"] = gpu_memory.get("used")
            gpu_entries[i]["memory_total"] = gpu_memory.get("total")


_METRIC_EXTRACTORS: dict[str, str] = {
    "cpu": "cpu",
    "memory": "memory",
    "gpu": "gpu",
    "vram": "vram",
}


def filter_metrics(record: dict, metrics: list[str] | None) -> dict:
    """Filter a metrics record to include only the requested metric types.

    Args:
        record: A single metrics record from storage.
        metrics: List of metric types to include. Valid values are
            "cpu", "memory", "gpu", "vram". If None, all metrics are included.

    Returns:
        A filtered metrics record containing only the requested fields.
    """
    if not metrics:
        return record

    result: dict = {"timestamp": record.get("timestamp")}
    gpu_list = record.get("gpu", [])

    for metric in metrics:
        if metric == "cpu":
            _extract_cpu(record, result)
        elif metric == "memory":
            _extract_memory(record, result)
        elif metric in ("gpu", "vram") and gpu_list:
            gpu_entries = _ensure_gpu_entries(result, gpu_list)
            if metric == "gpu":
                _extract_gpu_utilization(gpu_entries, gpu_list)
            else:
                _extract_vram(gpu_entries, gpu_list)

    return result


def filter_by_time_range(
    history: list[dict],
    *,
    since: str | None = None,
    until: str | None = None,
) -> list[dict]:
    """Filter history records by time range.

    Args:
        history: List of metrics records.
        since: ISO 8601 datetime string. Only records at or after this time are included.
        until: ISO 8601 datetime string. Only records at or before this time are included.

    Returns:
        Filtered list of metrics records within the specified time range.
    """
    if not since and not until:
        return history

    since_dt = datetime.fromisoformat(since) if since else None
    until_dt = datetime.fromisoformat(until) if until else None

    result = []
    for record in history:
        timestamp_str = record.get("timestamp")
        if not timestamp_str:
            continue

        record_dt = datetime.fromisoformat(timestamp_str)

        if since_dt and record_dt < since_dt:
            continue
        if until_dt and record_dt > until_dt:
            continue

        result.append(record)

    return result


def apply_limit(history: list[dict], limit: int | None) -> list[dict]:
    """Apply a limit to return only the most recent records.

    Args:
        history: List of metrics records (assumed chronologically ordered).
        limit: Maximum number of records to return. If None, all records are returned.

    Returns:
        The last ``limit`` records from the history.
    """
    if limit is None or limit <= 0:
        return history
    return history[-limit:]
