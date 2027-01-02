# Twin3D Backend (`twin3d/backend`)

FastAPI + WebSocket backend service that ingests tracked floor coordinates from Redis Streams (`tracks:{cam}`, `camstatus`), maintains live floor state, evaluates zone/occupancy alerts (`AlertEngine`), fans out 10 Hz snapshots to connected 3D frontend clients (`/ws/live`), and batches historical positions to PostgreSQL.

---

## Key Files

| File | Purpose |
|------|---------|
| `app/main.py` | Active FastAPI entrypoint (`app.main:app`) — Redis ingest, 10 Hz WebSocket fan-out, alert evaluation, optional PostgreSQL history flush |
| `app/alerts.py` | `Zone`, `AlertEngine`, and ray-casting `point_in_polygon` rules (`zone_enter`, `occupancy_exceeded`) |
| `app/data/floor_f1.json` | Floor dimensions (`F1`, 40 m × 25 m), restricted/monitored zone polygons, and camera positions |
| `app/main_multi_floor.py` | Experimental 3-floor (`F1`/`F2`/`F3`) backend variant |
| `sql/init.sql` | PostgreSQL schema (`positions` partitioned table, `alerts`, `users`) |
| `requirements.txt` | Python dependencies (`fastapi`, `uvicorn[standard]`, `redis`, `orjson`, `asyncpg`, `pytest`, `httpx`, etc.) |
| `Dockerfile` | Container image (`python:3.11-slim`) running `uvicorn app.main:app --host 0.0.0.0 --port 8000` |
| `tests/test_alerts.py` | Unit tests for polygon checks, cooldowns, and occupancy limits |

---

## How to Run the Backend

### Option 1: Docker Compose (Recommended)

From the `twin3d` directory (requires **Docker Desktop** running):

```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d

# Start Redis 7, PostgreSQL 16, Backend API (port 8000), and Frontend (port 5173)
docker-compose up -d --build
```

- **Start only backend + Redis + PostgreSQL:**
  ```powershell
  docker-compose up -d --build api
  ```
- **Check container status & logs:**
  ```powershell
  docker-compose ps
  docker-compose logs -f api
  ```
- **Feed simulated people (100 people across 4 cameras at 10 Hz):**
  ```powershell
  ..\.venv\Scripts\python.exe tools/fake_producer.py --people 100 --cams 4 --hz 10 --redis redis://127.0.0.1:6380/0
  ```
  *(Or run the built-in 200-person demo profile: `docker-compose --profile demo up -d --build`)*

---

### Option 2: Run Locally on Windows (Without Docker for the API)

1. **Ensure Redis 7+ is running** (for example, Docker `redis:7` exposed on `127.0.0.1:6380`, or Memurai / WSL2 Redis 7 on `6379`).
2. **Install backend dependencies** into `.venv` (Python 3.12):
   ```powershell
   cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d\backend
   ..\..\.venv\Scripts\pip.exe install -r requirements.txt
   ```
3. **Configure environment variables & start Uvicorn:**
   ```powershell
   $env:REDIS_URL="redis://127.0.0.1:6380/0"
   $env:CAMERAS="cam01,cam02,cam03,cam04"
   ..\..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   *(Leave `DATABASE_URL` unset if running without PostgreSQL; the backend logs a warning and runs in-memory without history persistence.)*

---

### Verify & Test

- **Health check:** http://localhost:8000/api/health
- **Interactive API docs (Swagger):** http://localhost:8000/docs
- **REST endpoints:** `/api/floor` (and `/api/floors`), `/api/zones`, `/api/cameras`, `/api/alerts`
- **WebSocket stream:** `ws://localhost:8000/ws/live`
- **Run unit tests:**
  ```powershell
  cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d\backend
  ..\..\.venv\Scripts\python.exe -m pytest -q
  ```

---

## Backend Challenges & How They Were Solved

### 1. Legacy Windows Redis Compatibility (`unknown command 'HELLO'`)
- **Challenge:** Older Windows Redis builds (v3.2 on port `6379`) do not support the RESP3 `HELLO` handshake used by `redis>=5.0` or **Redis Streams** (`XADD` / `XREAD`, introduced in Redis 5.0). Pointing the backend at port `6379` causes `ingest_loop` to fail continuously.
- **Fix:** Use official `redis:7` inside Docker Compose (`twin3d/compose.yml`), mapped to host port **`6380:6379`** so local producers/workers can connect to `redis://127.0.0.1:6380/0` without conflicting with port `6379`.

### 2. Incomplete Stage 2 Database / Auth Scaffolding
- **Challenge:** Adding partial imports such as `from .database import get_db`, `from .auth.jwt import ...`, or `Session` before `database.py` and the `auth/` package exist causes `ModuleNotFoundError` and prevents Uvicorn from booting. Additionally, files like `auth.jwt.py` cannot be imported as nested modules in Python.
- **Fix:** Keep `app/main.py` self-contained until Stage 2 modules and Alembic migrations are complete, and load `asyncpg` dynamically via `importlib` so PostgreSQL remains optional during local development.

### 3. API Route & WebSocket Contract Drift Between Backend and Frontend
- **Challenge:** `frontend/src/live.ts` fetches `/api/floor` and filters incoming WebSocket alerts using `m.t === "alert"`. When backend refactoring renamed `/api/floor` to `/api/floors` or omitted `"t": "alert"` in `alerts.py`, the 3D frontend failed initial metadata loading or dropped live alerts.
- **Fix:** `app/main.py` exposes both `@api.get("/floor")` and `@api.get("/floors")`, and `emit_alert()` enforces `a.setdefault("t", "alert")`.

### 4. Camera Stream Filtering (`CAMERAS` Env Mismatch)
- **Challenge:** `ingest_loop` only reads `tracks:{cam}` streams configured in the `CAMERAS` environment variable (`twin3d/.env`). Running a 4-camera producer (`--cams 4`) while `CAMERAS=cam01` causes 75% of tracked people (`cam02`–`cam04`) to be silently ignored.
- **Fix:** Keep `CAMERAS` in `twin3d/.env` aligned with the active source (`CAMERAS=cam01` for single-camera CV, `CAMERAS=cam01,cam02,cam03,cam04` for 4-camera simulation).

### 5. High-Frequency Fan-Out & Memory Growth Under Load
- **Challenge:** Broadcasting 10 Hz snapshots to slow browser clients can stall the event loop, while `world`, `last_store`, and `pos_buffer` can grow indefinitely when people leave or PostgreSQL is offline.
- **Fix:**
  - `Hub` gives each WebSocket client a bounded `asyncio.Queue(maxsize=5)` and drops the oldest snapshot for slow consumers instead of blocking.
  - `broadcast_loop` evicts stale person IDs after `STALE_S = 3.0` seconds and cleans up `last_store`.
  - `flush_loop` clears `pos_buffer` when `pool is None` and caps backlog size to prevent unbounded RAM usage.

### 6. Windows Python & Docker Tooling Quirks
- **Challenge:** Mismatched Python environments (e.g., Python 3.14 `.venv` missing packages vs. Python 3.12), `compose.yml` vs. `docker-compose.yml` filename expectations on older `docker-compose` binaries, and stopped Docker Desktop services block startup.
- **Fix:** Run the backend inside Docker (`python:3.11-slim` from `backend/Dockerfile`) or in the Python 3.12 `.venv`, keep `docker-compose.yml` synced with `compose.yml`, and ensure Docker Desktop is running before `docker-compose up`.
