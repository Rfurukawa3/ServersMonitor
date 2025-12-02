"""Healthcheck script to monitor GPU count."""

import os
import sys

import httpx


def main() -> None:
    """Check GPU metrics and exit with status 1 if insufficient."""
    gpu_num_str = os.getenv("GPU_NUM", "1")
    if not gpu_num_str:
        sys.exit(0)

    try:
        gpu_num = int(gpu_num_str)
    except ValueError:
        sys.exit(1)

    port = os.getenv("SRVMNT_WORKER_PORT", "8125")
    url = f"http://localhost:{port}/metrics"

    try:
        response = httpx.get(url, timeout=3.0)
        if response.status_code != 200:  # noqa: PLR2004
            sys.exit(1)

        data = response.json()
        gpus = data.get("gpu", [])

        if len(gpus) < gpu_num:
            sys.exit(1)

    except Exception:  # noqa: BLE001
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
