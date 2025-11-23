"""Hardware schemas."""

from pydantic import BaseModel


class MemoryInfo(BaseModel):
    """Memory information."""

    total: int
    used: int
    percent: float


class GPUInfo(BaseModel):
    """GPU information."""

    index: int
    name: str
    utilization: float
    memory: MemoryInfo


class SystemInfo(BaseModel):
    """System information."""

    cpu_name: str
    gpu_names: list[str]
    total_memory: int


class SystemMetrics(BaseModel):
    """System metrics."""

    timestamp: str
    cpu_name: str
    cpu_utilization: float
    memory: MemoryInfo
    gpu: list[GPUInfo]
