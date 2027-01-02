# BE_Project_main/twin3d - API Endpoints Reference

## REST API Endpoints

### Health Check
**GET** `/api/health`
- **Description**: System health check with person count
- **Response**:
  ```json
  {
    "status": "ok",
    "people": 0,
    "ws_clients": 0,
    "ws_dropped": 0,
    "db": false
  }
  ```
- **Purpose**: Quick status check for frontend and monitoring

### Floor Configuration
**GET** `/api/floors`
- **Description**: Floor configurations and person counts per floor
- **Response**:
  ```json
  {
    "floors": {
      "F1": {"person_count": 0, "dimensions": {"width": 40, "height": 25}},
      "F2": {"person_count": 0, "dimensions": {"width": 40, "height": 25}},
      "F3": {"person_count": 0, "dimensions": {"width": 40, "height": 25}}
    },
    "total_people": 0,
    "building_length": 100.0
  }
  ```
- **Purpose**: Frontend displays person counts per floor

### Zone Definitions
**GET** `/api/zones`
- **Description**: Zone configurations with type and occupancy limits
- **Response**:
  ```json
  [
    {"id": 1, "name": "Server room", "type": "restricted", "polygon": [[30,15],[40,15],[40,25],[30,25]], "max_occupancy": 100},
    {"id": 2, "name": "Lobby", "type": "monitored", "polygon": [[0,0],[14,0],[14,10],[0,10]], "max_occupancy": 60},
    {"id": 3, "name": "Cash office", "type": "restricted", "polygon": [[0,18],[8,18],[8,25],[0,25]]}
  ]
  ```
- **Purpose**: Zone-based alert triggering and occupancy monitoring

### Camera Status
**GET** `/api/cameras`
- **Description**: Camera statuses and assignments
- **Response**:
  ```json
  [
    {"id": "cam01", "name": "Entrance", "x": 2, "y": 2, "floor": "F1", "state": "online", "fps": 10.0},
    {"id": "cam02", "name": "East hall", "x": 38, "y": 2, "floor": "F1", "state": "online", "fps": 10.0},
    {"id": "cam03", "name": "West corridor", "x": 2, "y": 23, "floor": "F1", "state": "online", "fps": 10.0},
    {"id": "cam04", "name": "Server wing", "x": 38, "y": 23, "floor": "F1", "state": "online", "fps": 10.0}
  ]
  ```
- **Purpose**: Frontend displays camera status and assignments

### Alert History
**GET** `/api/alerts`
- **Description**: Recent alert history
- **Response**:
  ```json
  []
  ```
- **Purpose**: Review historical alerts for security analysis

### WebSocket Live Stream
**WS** `/ws/live`
- **Description**: Real-time person tracking and status updates
- **Message Types**:
  - `snap`: Person snapshot `{t: "snap", ts: 1735000000.2, floor: "F1", people: [[17, 12.43, 5.87]]}`
  - `cam`: Camera status `{t: "cam", cam: "cam01", state: "online", fps: 10.0, ts: 1735000001.0}`
  - `alert`: Zone alert `{t: "alert", id: 991, type: "zone_enter", zone: "Server room", tid: 17, ts: 1735000002.4, severity: "high"}`
- **Snapshot Rate**: 10 Hz (every 100 ms)
- **Purpose**: Real-time data to frontend 3D twin

### API Authentication (Stage 2)
- **Endpoint**: All endpoints except `/api/health`
- **Authentication**: API key bearer token
- **Header**: `Authorization: Bearer <api_key>`
- **Purpose**: Secure the API for production use

### Database Schema Documentation
Refer to `alembic/versions/initial_schema.py` for the complete SQLAlchemy model definitions and migration script.

### Running the Backend & Known Challenges
Refer to [`backend/README.md`](../backend/README.md) for step-by-step instructions on running the FastAPI backend (Docker Compose and local Uvicorn), verifying endpoints, running `pytest`, and resolving common backend challenges (Redis 7 Streams compatibility, optional PostgreSQL/asyncpg fallback, contract alignment, and backpressure).

### Data Flow
1. **CV Service** → Redis Streams (`tracks:cam01` through `tracks:cam04`)
2. **Backend Ingest Loop** → PostgreSQL (`positions`, `alerts` tables)
3. **Backend Broadcast Loop** → WebSocket (`/ws/live`)
4. **Frontend** consumes WebSocket data for 3D twin display

================================================================================
CONTRACT REFERENCES
================================================================================

For the complete contract specifications, refer to:
- `docs/contracts/tracks_v1.md` - CV to backend data contract
- `docs/contracts/coordinates.md` - Floor coordinate system
- `docs/contracts/` - Additional contract documents

================================================================================
QUICK REFERENCE
================================================================================

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/health` | GET | System health check | ✅ Working |
| `/api/floors` | GET | Floor configurations | ✅ Working |
| `/api/zones` | GET | Zone definitions | ✅ Working |
| `/api/cameras` | GET | Camera statuses | ✅ Working |
| `/api/alerts` | GET | Alert history | ✅ Working |
| `/ws/live` | WS | Real-time data stream | ✅ Working |

================================================================================