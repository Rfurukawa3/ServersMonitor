"""Tests for MCP server filters module."""

from srvmntbackend.mcp_server.filters import apply_limit, filter_by_time_range, filter_metrics

SAMPLE_RECORD = {
    "timestamp": "2023-01-01T00:00:00+00:00",
    "cpu_utilization": 10.0,
    "memory": {
        "total": 16000000000,
        "used": 8000000000,
        "percent": 50.0,
    },
    "gpu": [
        {
            "index": 0,
            "name": "NVIDIA GeForce RTX 3090",
            "utilization": 92,
            "memory": {
                "total": 24000000000,
                "used": 18000000000,
                "percent": 75,
            },
        }
    ],
}

SAMPLE_HISTORY = [
    {
        "timestamp": "2023-01-01T00:00:00+00:00",
        "cpu_utilization": 10.0,
        "memory": {"total": 16000000000, "used": 8000000000, "percent": 50.0},
        "gpu": [{"index": 0, "utilization": 92, "memory": {"total": 24000000000, "used": 18000000000, "percent": 75}}],
    },
    {
        "timestamp": "2023-01-01T00:00:30+00:00",
        "cpu_utilization": 15.0,
        "memory": {"total": 16000000000, "used": 10000000000, "percent": 62.5},
        "gpu": [{"index": 0, "utilization": 85, "memory": {"total": 24000000000, "used": 12000000000, "percent": 50}}],
    },
    {
        "timestamp": "2023-01-01T00:01:00+00:00",
        "cpu_utilization": 20.0,
        "memory": {"total": 16000000000, "used": 4000000000, "percent": 25.0},
        "gpu": [{"index": 0, "utilization": 80, "memory": {"total": 24000000000, "used": 6000000000, "percent": 25}}],
    },
]


class TestFilterMetrics:
    """Tests for filter_metrics function."""

    def test_no_filter_returns_original(self):
        result = filter_metrics(SAMPLE_RECORD, None)
        assert result == SAMPLE_RECORD

    def test_empty_list_returns_original(self):
        result = filter_metrics(SAMPLE_RECORD, [])
        assert result == SAMPLE_RECORD

    def test_filter_cpu_only(self):
        result = filter_metrics(SAMPLE_RECORD, ["cpu"])
        assert result["timestamp"] == "2023-01-01T00:00:00+00:00"
        assert result["cpu_utilization"] == 10.0
        assert "memory_percent" not in result
        assert "gpu" not in result

    def test_filter_memory_only(self):
        result = filter_metrics(SAMPLE_RECORD, ["memory"])
        assert result["timestamp"] == "2023-01-01T00:00:00+00:00"
        assert result["memory_percent"] == 50.0
        assert result["memory_used"] == 8000000000
        assert result["memory_total"] == 16000000000
        assert "cpu_utilization" not in result
        assert "gpu" not in result

    def test_filter_gpu_only(self):
        result = filter_metrics(SAMPLE_RECORD, ["gpu"])
        assert result["timestamp"] == "2023-01-01T00:00:00+00:00"
        assert len(result["gpu"]) == 1
        assert result["gpu"][0]["utilization"] == 92
        assert result["gpu"][0]["index"] == 0
        assert "memory_percent" not in result["gpu"][0]
        assert "cpu_utilization" not in result

    def test_filter_vram_only(self):
        result = filter_metrics(SAMPLE_RECORD, ["vram"])
        assert result["timestamp"] == "2023-01-01T00:00:00+00:00"
        assert len(result["gpu"]) == 1
        assert result["gpu"][0]["memory_percent"] == 75
        assert result["gpu"][0]["memory_used"] == 18000000000
        assert result["gpu"][0]["memory_total"] == 24000000000
        assert "utilization" not in result["gpu"][0]

    def test_filter_multiple_metrics(self):
        result = filter_metrics(SAMPLE_RECORD, ["cpu", "memory"])
        assert result["cpu_utilization"] == 10.0
        assert result["memory_percent"] == 50.0
        assert "gpu" not in result

    def test_filter_gpu_and_vram(self):
        result = filter_metrics(SAMPLE_RECORD, ["gpu", "vram"])
        assert len(result["gpu"]) == 1
        assert result["gpu"][0]["utilization"] == 92
        assert result["gpu"][0]["memory_percent"] == 75


class TestFilterByTimeRange:
    """Tests for filter_by_time_range function."""

    def test_no_range_returns_original(self):
        result = filter_by_time_range(SAMPLE_HISTORY)
        assert result == SAMPLE_HISTORY

    def test_since_filter(self):
        result = filter_by_time_range(
            SAMPLE_HISTORY,
            since="2023-01-01T00:00:30+00:00",
        )
        assert len(result) == 2
        assert result[0]["timestamp"] == "2023-01-01T00:00:30+00:00"
        assert result[1]["timestamp"] == "2023-01-01T00:01:00+00:00"

    def test_until_filter(self):
        result = filter_by_time_range(
            SAMPLE_HISTORY,
            until="2023-01-01T00:00:30+00:00",
        )
        assert len(result) == 2
        assert result[0]["timestamp"] == "2023-01-01T00:00:00+00:00"
        assert result[1]["timestamp"] == "2023-01-01T00:00:30+00:00"

    def test_since_and_until(self):
        result = filter_by_time_range(
            SAMPLE_HISTORY,
            since="2023-01-01T00:00:15+00:00",
            until="2023-01-01T00:00:45+00:00",
        )
        assert len(result) == 1
        assert result[0]["timestamp"] == "2023-01-01T00:00:30+00:00"

    def test_no_matching_records(self):
        result = filter_by_time_range(
            SAMPLE_HISTORY,
            since="2024-01-01T00:00:00+00:00",
        )
        assert len(result) == 0


class TestApplyLimit:
    """Tests for apply_limit function."""

    def test_no_limit_returns_original(self):
        result = apply_limit(SAMPLE_HISTORY, None)
        assert result == SAMPLE_HISTORY

    def test_zero_limit_returns_original(self):
        result = apply_limit(SAMPLE_HISTORY, 0)
        assert result == SAMPLE_HISTORY

    def test_limit_returns_latest(self):
        result = apply_limit(SAMPLE_HISTORY, 1)
        assert len(result) == 1
        assert result[0]["timestamp"] == "2023-01-01T00:01:00+00:00"

    def test_limit_two(self):
        result = apply_limit(SAMPLE_HISTORY, 2)
        assert len(result) == 2
        assert result[0]["timestamp"] == "2023-01-01T00:00:30+00:00"

    def test_limit_exceeds_length(self):
        result = apply_limit(SAMPLE_HISTORY, 100)
        assert result == SAMPLE_HISTORY
