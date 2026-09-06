# Design Document

## System Architecture

The system consists of a **Master** server and multiple **Worker** servers.

- **Master**: Central server that aggregates data and hosts the web interface.
  - **Frontend**: A Single Page Application (SPA) built with React and Vite. It visualizes the monitoring data.
  - **Backend**: A FastAPI application that periodically polls Workers for metrics, stores the history, and provides APIs for the Frontend.
- **Worker**: A lightweight FastAPI agent running on each GPU server to be monitored. It collects system metrics (CPU, GPU, RAM) using `nvidia-ml-py` and standard libraries.

## Directory Structure

```
ServersMonitor/
├── master/
│   ├── frontend/               # React + Vite application
│   │   ├── src/
│   │   │   ├── components/     # Reusable UI components
│   │   │   ├── pages/          # Page components
│   │   │   ├── hooks/          # Custom React hooks (e.g., for API fetching)
│   │   │   ├── types/          # TypeScript type definitions
│   │   │   ├── utils/          # Utility functions
│   │   │   ├── App.tsx         # Main application component
│   │   │   └── main.tsx        # Entry point
│   │   ├── public/
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   ├── vite.config.ts
│   │   └── Dockerfile
│   ├── backend/                # FastAPI application
│   │   ├── src/srvmntbackend/
│   │   │   ├── __init__.py
│   │   │   ├── main.py         # App entry point
│   │   │   ├── api/            # API route handlers
│   │   │   │   └── endpoints/
│   │   │   ├── core/           # Core logic (config, logging)
│   │   │   ├── models/         # Pydantic models
│   │   │   ├── services/       # Business logic (polling, data storage)
│   │   │   └── schemas/        # API schemas
│   │   ├── logs/               # JSON storage for metrics history
│   │   ├── config.json         # Master configuration (workers list, interval)
│   │   ├── pyproject.toml      # Python dependencies (uv)
│   │   └── Dockerfile
│   ├── docker-compose.yml      # Orchestration for Master (Frontend + Backend)
│   └── .env                    # Environment variables (Ports)
├── worker/
│   ├── src/srvmntworker/       # FastAPI application
│   │   ├── __init__.py
│   │   ├── main.py             # App entry point
│   │   ├── api/                # API route handlers
│   │   ├── core/               # Core logic
│   │   ├── services/           # Metric collection logic (nvidia-ml-py)
│   │   └── schemas/            # API schemas
│   ├── pyproject.toml          # Python dependencies (uv)
│   ├── Dockerfile
│   ├── docker-compose.yml      # Orchestration for Worker
│   └── .env                    # Environment variables (Port)
└── README.md
```

## Component Roles & Responsibilities

### Master Frontend

- **Tech Stack**: TypeScript, React, Vite, Recharts (for graphs).
- **Base URL**: `/ServersMonitor/` (e.g. `http://{IP}:{SRVMNT_FRONTEND_PORT}/ServersMonitor/`)
- **Responsibilities**:
  - Display a sidebar with a list of monitored workers.
  - Allow filtering of visible workers via checkboxes.
  - Display "Cards" for current status of each worker (Specs + Real-time usage).
  - Display "Graphs" for historical usage data (CPU, GPU, RAM, VRAM).
  - Fetch data from Master Backend APIs.

### Master Backend

- **Tech Stack**: Python, FastAPI.
- **Responsibilities**:
  - Load configuration from `config.json`.
  - **Polling Service**: Run a background task that queries each Worker's API at the specified `interval`.
  - **Data Storage**: Save collected metrics to `logs/{worker_name}.json`. Maintain only the latest `save_num` records.
  - **API Provider**: Serve aggregated data to the Frontend.
    - `GET /api/config`: Return worker list and settings.
    - `GET /api/status`: Return latest status for all workers.
    - `GET /api/history`: Return historical data for graphs.

### Worker

- **Tech Stack**: Python, FastAPI, nvidia-ml-py, psutil (implied for CPU/RAM).
- **Responsibilities**:
  - **Metric Collection**: Gather real-time system stats.
    - CPU Usage, RAM Usage (psutil).
    - GPU Usage, VRAM Usage, GPU Specs (nvidia-ml-py).
  - **API Provider**:
    - `GET /info`: Static hardware specs (CPU Name, GPU Name, Total Memory).
    - `GET /metrics`: Dynamic usage stats.

## Data Models

### Master Configuration (`master/backend/config.json`)

```json
{
  "workers": [
    {
      "name": "server-1",
      "url": "http://192.168.1.10:8125"
    }
  ],
  "interval": 30,
  "save_num": 300000
}
```

### Metric Data Structure (Stored in `logs/{worker_name}.json`)

```json
[
  {
    "timestamp": "2014-10-10T13:50:00+09:00",
    "cpu_utilization": 15,
    "memory": {
      "total": 32000000000,
      "used": 8000000000,
      "percent": 25
    },
    "gpu": [
      {
        "index": 0,
        "name": "NVIDIA GeForce RTX 3090",
        "utilization": 80,
        "memory": {
          "total": 24000000000,
          "used": 12000000000,
          "percent": 50
        }
      }
    ]
  },
  {
    "timestamp": "2014-10-10T13:50:30+09:00",
    "cpu_utilization": 17,
    "memory": {
      "total": 32000000000,
      "used": 8000000000,
      "percent": 25
    },
    "gpu": [
      {
        "index": 0,
        "name": "NVIDIA GeForce RTX 3090",
        "utilization": 85,
        "memory": {
          "total": 24000000000,
          "used": 12000000000,
          "percent": 50
        }
      }
    ]
  }
]
```
