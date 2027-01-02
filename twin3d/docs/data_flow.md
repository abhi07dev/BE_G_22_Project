# BE_Project_main/twin3d - Data Flow Documentation

## End-to-End Data Flow

### Overview
This document describes the complete data flow from CV service detection to frontend display.

### Data Flow Path

```
1. CV Service (Camera Input)
   └─► 2. Redis Streams (tracks:cam01 through tracks:cam04)
   └─► 3. Backend Ingest Loop (FastAPI)
   └─► 4. PostgreSQL (positions, alerts tables)
   └─► 5. Backend Broadcast Loop
   └─► 6. WebSocket /ws/live
   └─► 7. Frontend (3D Twin Display)
```

### Step 1: CV Service → Redis Streams
- **Source**: CV service (Python YOLO + ByteTrack)
- **Output**: Redis Streams `tracks:cam01` through `tracks:cam04`
- **Message Format**:
  ```json
  {"v":1,"cam":"cam01","ts":1735000000.123,"frame":1042,"objs":[{"tid":17,"x":12.43,"y":5.87,"conf":0.81}]}
  ```
- **Fields**:
  - `v`: Schema version (1)
  - `cam`: Camera identifier (cam01, cam02, etc.)
  - `ts`: Timestamp in UTC seconds (float)
  - `frame`: Frame number
  - `objs`: Array of tracked objects
    - `tid`: Tracking ID (per-camera)
    - `gid`: Global ID (optional, Stage 3+)
    - `x`, `y`: Floor coordinates in metres
    - `conf`: Confidence score (0-1)

### Step 2: Redis Streams → Backend Ingest Loop
- **Consumer**: FastAPI `ingest_loop` task
- **Consumer Group**: `twin3d-ingest-group`
- **Processing Rate**: 10 FPS (50ms block timeout)
- **Validation**:
  - JSON parse validation
  - Object structure validation
  - Floor coordinate bounds checking
- **Acknowledgment**: `XACK` after successful processing
- **Backpressure**: 
  - `maxlen=5000` on Redis streams
  - Consumer group pause on DB saturation
  - Circuit breaker for DB failures

### Step 3: Backend Ingest Loop → PostgreSQL
- **Table**: `positions` (partitioned by day)
- **Columns**:
  - `ts`: timestamptz (capture timestamp)
  - `cam_id`: String (cam01, cam02, etc.)
  - `gid`: Integer (person global ID)
  - `x`: Float (metres, floor x-coordinate)
  - `y`: Float (metres, floor y-coordinate)
  - `conf`: Float (confidence 0-1)
- **Partitioning**: Daily partitions (`positions_YYYY_MM_DD`)
- **Index**: `(ts, gid)` for query performance
- **Heartbeat**: 5-second camstatus messages to Redis stream `camstatus`

### Step 3: Backend Broadcast Loop → WebSocket
- **Rate**: 10 Hz (every 100 ms)
- **Message Format** (M3 contract):
  - `snap`: `{t: "snap", ts: 1735000000.2, floor: "F1", people: [[17, 12.43, 5.87]]}`
  - `cam`: `{t: "cam", cam: "cam01", state: "online", fps: 10.0, ts: 1735000001.0}`
  - `alert`: `{t: "alert", id: 991, type: "zone_enter", zone: "Server room", tid: 17, ts: 1735000002.4, severity: "high"}`
- **Client Queue**: Bounded queue of 5 snapshots (slow clients lose old data)
- **Purpose**: Real-time 3D twin display update

### Step 4: WebSocket → Frontend
- **Client**: React + Three.js frontend
- **State Management**: Zustand store (`useUI`)
- **Data Consumption**:
  - Person positions for 3D placement
  - Zone alerts for warning displays
  - Camera status for status indicators
  - Person count for dashboard widgets
- **Floor Coordinate Mapping**:
  - World (x, y) → Three.js scene (x, 0.85, -y)
  - Floor origin at (0, 0) maps to scene bottom-left
  - Calibration via homography matrix (`calib/*.json`)

### Step 5: Frontend Display
- **3D Scene**: Three.js with instanced person meshes
- **Person Meshes**: Cylinders with ID labels
- **Zone Polygons**: Colored overlays (red for restricted, blue for monitored)
- **Alert Notifications**: Pop-up warnings for zone violations
- **Person Count**: Header display of total persons per floor

### Data Durability

| Component | Persistence | Retention |
|-----------|-------------|-----------|
| Redis Streams | Volatile (unless persisted) | Configurable TTL |
| PostgreSQL `positions` | Persistent | Configurable (Week 3: no persistence, Stage 4: permanent) |
| PostgreSQL `alerts` | Persistent | Indefinite |
| WebSocket State | Volatile (per session) | Session duration |
| Frontend State | Volatile (React state) | Component lifecycle |

### Error Handling & Backpressure

#### Redis Stream Failures
- Consumer group auto-reconnection
- Message NACK on parse failure
- 5-second retry loop on connection loss
- Circuit breaker after 5 consecutive failures

#### Database Failures
- Circuit breaker (open after 5 failures, reset after 30s)
- Batch write failure → log and continue
- Lost frames → graceful degradation (continue processing)

#### WebSocket Disconnections
- Automatic reconnection with exponential backoff (500ms → 8s)
- State restoration on reconnection
- Lost snapshot recovery on reconnection

### Monitoring & Metrics

#### Redis Metrics
- Stream length (`XLEN tracks:cam01`)
- Consumer lag (pending messages)
- Publish rate (messages/second)
- Error rate (parse failures per minute)

#### Backend Metrics
- Persons tracked per floor
- Alert rate per zone
- WebSocket connection count
- Database query performance
- Memory usage (partitioned tables)

#### Frontend Metrics
- Person count per floor
- WebSocket connection status
- Alert count display
- Frame rate (FPS) display

================================================================================
DATA CONTRACT SUMMARY
================================================================================

| From → To | Channel | Format | Frequency |
|-----------|---------|--------|-----------|
| CV → Backend | Redis Streams | JSON (tracks) | 10 Hz |
| Backend → DB | PostgreSQL | SQL rows | 10 Hz |
| Backend → Frontend | WebSocket | JSON (snap/cam/alert) | 10 Hz (100 ms) |
| Frontend ↔ Backend | HTTP REST | JSON | On-demand |

================================================================================