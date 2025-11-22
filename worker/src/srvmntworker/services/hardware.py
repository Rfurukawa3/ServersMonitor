"""Hardware service."""

import contextlib
import datetime
import platform

import psutil
import pynvml

from srvmntworker.schemas.hardware import GPUInfo, MemoryInfo, SystemInfo, SystemMetrics


class HardwareService:
    """Service for collecting hardware metrics."""

    def __init__(self) -> None:
        """Initialize the hardware service."""
        try:
            pynvml.nvmlInit()
            self.has_gpu = True
        except pynvml.NVMLError:
            self.has_gpu = False

    def __del__(self) -> None:
        """Clean up resources."""
        if self.has_gpu:
            with contextlib.suppress(pynvml.NVMLError):
                pynvml.nvmlShutdown()

    def get_system_info(self) -> SystemInfo:
        """Get system information."""
        cpu_name = platform.processor()
        total_memory = psutil.virtual_memory().total

        gpu_names = []
        if self.has_gpu:
            device_count = pynvml.nvmlDeviceGetCount()
            for i in range(device_count):
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                name = pynvml.nvmlDeviceGetName(handle)
                # nvmlDeviceGetName returns bytes in older versions, str in newer?
                # It usually returns str in Python 3 bindings, but let's be safe if needed.
                # Actually nvidia-ml-py returns str.
                gpu_names.append(name)

        return SystemInfo(
            cpu_name=cpu_name,
            gpu_names=gpu_names,
            total_memory=total_memory,
        )

    def get_metrics(self) -> SystemMetrics:
        """Get system metrics."""
        # CPU
        cpu_percent = psutil.cpu_percent(interval=None)

        # RAM
        mem = psutil.virtual_memory()
        memory_info = MemoryInfo(
            total=mem.total,
            used=mem.used,
            percent=mem.percent,
        )

        # GPU
        gpu_infos = []
        if self.has_gpu:
            device_count = pynvml.nvmlDeviceGetCount()
            for i in range(device_count):
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                name = pynvml.nvmlDeviceGetName(handle)
                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)

                gpu_infos.append(
                    GPUInfo(
                        index=i,
                        name=name,
                        utilization=float(util.gpu),
                        memory=MemoryInfo(
                            total=mem_info.total,
                            used=mem_info.used,
                            percent=round(mem_info.used / mem_info.total * 100, 1),
                        ),
                    )
                )

        return SystemMetrics(
            timestamp=datetime.datetime.now(datetime.UTC).isoformat(),
            cpu_utilization=cpu_percent,
            memory=memory_info,
            gpu=gpu_infos,
        )
