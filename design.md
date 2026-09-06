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
│   │   ├── nginx.conf          # Nginx configuration (API & MCP proxy)
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   ├── vite.config.ts
│   │   └── Dockerfile
│   ├── backend/                # FastAPI application
│   │   ├── src/srvmntbackend/
│   │   │   ├── __init__.py
│   │   │   ├── main.py         # App entry point (FastAPI + MCP mount)
│   │   │   ├── api/            # API route handlers
│   │   │   │   └── endpoints/
│   │   │   ├── core/           # Core logic (config, logging)
│   │   │   ├── mcp_server/     # MCP server module
│   │   │   │   ├── __init__.py # FastMCP instance creation & export
│   │   │   │   ├── tools.py    # MCP tool definitions
│   │   │   │   └── filters.py  # Metrics filtering & time range utilities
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

- **Tech Stack**: Python, FastAPI, FastMCP.
- **Responsibilities**:
  - Load configuration from `config.json`.
  - **Polling Service**: Run a background task that queries each Worker's API at the specified `interval`.
  - **Data Storage**: Save collected metrics to `logs/{worker_name}.json`. Maintain only the latest `save_num` records.
  - **API Provider**: Serve aggregated data to the Frontend.
    - `GET /api/config`: Return worker list and settings.
    - `GET /api/status`: Return latest status for all workers.
    - `GET /api/history`: Return historical data for graphs.
  - **MCP Server**: Provide MCP tools for AI agents via Streamable HTTP transport.
    - Endpoint: `/mcp` (proxied from `/ServersMonitor/mcp` via Nginx)
    - Tools: `list_servers`, `get_servers_status`, `get_server_history`, `get_servers_history`

### Worker

- **Tech Stack**: Python, FastAPI, nvidia-ml-py, psutil (implied for CPU/RAM).
- **Responsibilities**:
  - **Metric Collection**: Gather real-time system stats.
    - CPU Usage, RAM Usage (psutil).
    - GPU Usage, VRAM Usage, GPU Specs (nvidia-ml-py).
  - **API Provider**:
    - `GET /info`: Static hardware specs (CPU Name, GPU Name, Total Memory).
    - `GET /metrics`: Dynamic usage stats.

## MCP Server

### Overview

ServersMonitor は MCP (Model Context Protocol) の Streamable HTTP トランスポートに対応し、AI エージェントからサーバー監視情報へプログラマティックにアクセスできる。

### Architecture

- **ライブラリ**: [FastMCP](https://gofastmcp.com/) を使用
- **トランスポート**: Streamable HTTP
- **統合方式**: FastMCP の `http_app()` を既存 FastAPI アプリに ASGI マウント
- **エンドポイント**:
  - バックエンド内部: `http://backend:8025/mcp`
  - 外部公開: `http://{IPアドレス}:{SRVMNT_FRONTEND_PORT}/ServersMonitor/mcp`
    - Nginx がリバースプロキシで `/ServersMonitor/mcp` → `http://backend:8025/mcp` に転送

### Tools

#### `list_servers`

監視対象サーバーの一覧（サーバー名・URL）を取得する。

- **入力パラメータ**: なし
- **出力**: サーバー一覧の JSON 文字列

```json
{
  "servers": [
    {
      "name": "server-1",
      "url": "http://192.168.1.10:8125"
    },
    {
      "name": "server-2",
      "url": "http://192.168.1.11:8125"
    }
  ]
}
```

#### `get_servers_status`

サーバーの最新ステータス（オンライン/オフライン判定、最新メトリクス）を取得する。

- **入力パラメータ**:
  - `server_name` (str, optional): 特定サーバー名を指定した場合、そのサーバーのみ返す。省略時は全サーバーを返す。
- **出力**: ステータス情報の JSON 文字列

```json
{
  "servers": [
    {
      "name": "server-1",
      "status": "online",
      "metrics": {
        "timestamp": "2024-10-10T13:50:00+09:00",
        "cpu_utilization": 15,
        "memory": { "total": 32000000000, "used": 8000000000, "percent": 25 },
        "gpu": [
          {
            "index": 0,
            "name": "NVIDIA GeForce RTX 3090",
            "utilization": 80,
            "memory": { "total": 24000000000, "used": 12000000000, "percent": 50 }
          }
        ]
      }
    }
  ]
}
```

#### `get_server_history`

特定サーバーのメトリクス履歴を取得する。

- **入力パラメータ**:
  - `server_name` (str, required): 対象サーバー名
  - `metrics` (list[str], optional): 取得するメトリクスを絞り込む。`"cpu"`, `"memory"`, `"gpu"`, `"vram"` から指定。省略時は全メトリクスを返す。
  - `limit` (int, optional): 取得する最新の履歴件数。省略時は全件。
  - `since` (str, optional): ISO 8601 形式の日時文字列。この日時以降の履歴のみ返す。
  - `until` (str, optional): ISO 8601 形式の日時文字列。この日時以前の履歴のみ返す。
- **出力**: 履歴データの JSON 文字列

```json
{
  "server_name": "server-1",
  "history": [
    {
      "timestamp": "2024-10-10T13:50:00+09:00",
      "cpu_utilization": 15,
      "memory_percent": 25,
      "gpu": [
        { "index": 0, "utilization": 80, "memory_percent": 50 }
      ]
    }
  ]
}
```

メトリクスフィルタリングの動作:
- `"cpu"` → `cpu_utilization` を含む
- `"memory"` → `memory_percent`, `memory_used`, `memory_total` を含む
- `"gpu"` → `gpu[].utilization` を含む
- `"vram"` → `gpu[].memory_percent`, `gpu[].memory_used`, `gpu[].memory_total` を含む

#### `get_servers_history`

全サーバーのメトリクス履歴を一括取得する。

- **入力パラメータ**:
  - `metrics` (list[str], optional): `get_server_history` と同様のフィルタリング。
  - `limit` (int, optional): 各サーバーの取得する最新の履歴件数。省略時は全件。
  - `since` (str, optional): ISO 8601 形式の日時文字列。この日時以降の履歴のみ返す。
  - `until` (str, optional): ISO 8601 形式の日時文字列。この日時以前の履歴のみ返す。
- **出力**: 全サーバーの履歴データの JSON 文字列

```json
{
  "servers": [
    {
      "server_name": "server-1",
      "history": [...]
    },
    {
      "server_name": "server-2",
      "history": [...]
    }
  ]
}
```

### Implementation Details

#### Dependencies

- `fastmcp`: MCP サーバーフレームワーク（`pyproject.toml` に追加）

#### Module Structure

```
master/backend/src/srvmntbackend/
└── mcp_server/
    ├── __init__.py       # FastMCP インスタンスの生成・エクスポート
    ├── tools.py          # ツール定義（list_servers, get_servers_status, get_server_history, get_servers_history）
    └── filters.py        # メトリクスフィルタリング・期間絞り込みのユーティリティ
```

#### Integration with FastAPI

`main.py` にて FastMCP の ASGI アプリを `/mcp` パスにマウントする。

```python
from srvmntbackend.mcp_server import mcp

# MCP Streamable HTTP app
mcp_app = mcp.http_app(path="/mcp", transport="streamable-http")
app.mount("/mcp", mcp_app)
```

#### Nginx Proxy

`nginx.conf` に MCP エンドポイントへのプロキシ設定を追加する。

```nginx
# Proxy MCP requests to backend
location /ServersMonitor/mcp {
    proxy_pass http://backend:8025/mcp;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header Connection '';
    proxy_http_version 1.1;
    chunked_transfer_encoding off;
    proxy_buffering off;
    proxy_cache off;
}
```

Streamable HTTP のレスポンスストリーミングを正しく機能させるために、`proxy_buffering off` と `chunked_transfer_encoding off` を設定する。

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
