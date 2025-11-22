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

- [ ] Initialize Vite project (`npm create vite@latest`)
- [ ] Install dependencies (`axios`, `recharts`, `lucide-react` etc.)
- [ ] Setup Tailwind CSS (if used) or custom CSS
- [ ] Implement `api/client.ts` (API wrapper)
- [ ] Create `components/Sidebar.tsx` (Worker selection)
- [ ] Create `components/WorkerCard.tsx` (Real-time status)
- [ ] Create `components/MetricsChart.tsx` (Historical graphs)
- [ ] Implement `App.tsx` (Layout & State management)
- [ ] Implement Unit tests
- [ ] Create `Dockerfile`

## Phase4: Integration & Deployment

- [ ] Create Master `docker-compose.yml` (Frontend + Backend)
- [ ] Verify Master <-> Worker communication
