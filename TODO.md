# Implementation Tasks

## Phase1: Worker (Python + FastAPI)

- [x] Add dependencies (`fastapi`, `uvicorn`, `nvidia-ml-py`, `psutil`)
- [x] Implement `core/config.py` (Environment variables)
- [x] Implement `services/hardware.py` (Hardware info & metrics collection)
- [x] Implement `api/endpoints/info.py` (`GET /info`)
- [x] Implement `api/endpoints/metrics.py` (`GET /metrics`)
- [x] Setup `main.py` and API router
- [x] Implement Unit tests
- [x] Create `Dockerfile` and `docker-compose.yml`

## Phase2: Master Backend (Python + FastAPI)

- [x] Add dependencies (`fastapi`, `uvicorn`, `httpx`)
- [x] Implement `core/config.py` (Load `config.json` & Env vars)
- [x] Implement `services/storage.py` (Read/Write `logs/{worker}.json`)
- [x] Implement `services/polling.py` (Background task to fetch worker metrics)
- [x] Implement `api/endpoints/status.py` (`GET /api/status`, `/api/history`)
- [x] Implement `api/endpoints/config.py` (`GET /api/config`)
- [x] Setup `main.py` and API router
- [x] Implement Unit tests
- [x] Create `Dockerfile`

## Phase3: Master Frontend (React + Vite)

- [x] Initialize Vite project (`npm create vite@latest`)
- [x] Install dependencies (`axios`, `recharts`, `lucide-react` etc.)
- [x] Setup Tailwind CSS (if used) or custom CSS
- [x] Implement `api/client.ts` (API wrapper)
- [x] Create `components/Sidebar.tsx` (Worker selection)
- [x] Create `components/WorkerCard.tsx` (Real-time status)
- [x] Create `components/MetricsChart.tsx` (Historical graphs)
- [x] Implement `App.tsx` (Layout & State management)
- [x] Implement Unit tests
- [x] Create `Dockerfile`

## Phase4: Integration & Deployment

- [ ] Create Master `docker-compose.yml` (Frontend + Backend)
- [ ] Verify Master <-> Worker communication
