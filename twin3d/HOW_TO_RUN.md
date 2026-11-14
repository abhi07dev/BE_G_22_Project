# BE_Project_main/twin3d - How to Run Guide

## 📋 Overview
This guide covers all ways to run the Twin3D person detection system, from laptop camera to full 3-floor IP camera setup.

---

## 🚀 Quick Start: Laptop Built-in Camera (Fastest)

### **One-Command Setup:**
```powershell
# 1. Start YOLO worker with laptop camera
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# 2. Start the API backend
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
uvicorn backend.app.main_multi_floor:app --host 0.0.0.0 --port 8000

# 3. Test the system
curl http://localhost:8000/api/health
# Expected: {"status":"ok","people":15,"floor_counts":{"F1":15,"F2":0,"F3":0},"active_floors":["F1","F2","F3"],"db":false}

# 4. View floor details
curl http://localhost:8000/api/floors

# 5. Open frontend (if available)
# http://localhost:5173
```

### **To Stop:**
- Press `Q` in the camera window
- Press `Ctrl+C` in the Python terminal
- Stop API: `Ctrl+C` in the uvicorn terminal

---

## 📱 Quick Start: Mobile IP Camera

### **Step 1: Get RTSP URL from Your Phone**

**For IP Webcam (Android):**
1. Install "IP Webcam" from Google Play Store
2. Open app → Tap **Start Server**
3. View RTSP URL shown (e.g., `rtsp://192.168.1.50:8080/h264_stream`)
4. Or Menu → **RTSP URL**

**For Other Apps:**
- DroidCam: Open app → Settings → RTSP URL shown
- AtHome Camera: Monitor → Settings → RTSP
- ManyCam: Main screen → Source → RTSP

**Test the URL:**
```powershell
# In PowerShell (separate window):
vlc.exe --open-url rtsp://192.168.1.50:8080/h264_stream
# Should show live video → URL is valid
```

### **Step 2: Update .env File**
```powershell
# From project directory
notepad .env
# Set the CAM01_URL to your RTSP URL
CAM01_URL=rtsp://192.168.1.50:8080/h264_stream
# Or keep other cameras empty
```

### **Step 3: Start CV Worker with IP Camera**
```powershell
# Floor 1 with IP camera
python -m cv.cv_service.worker_multi_floor --cam cam01 --url rtsp://192.168.1.50:8080/h264_stream --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# Or using .env (worker reads CAM01_URL automatically):
python -m cv.cv_service.worker_multi_floor --cam cam01 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
```

### **Step 4: Start API Backend**
```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
uvicorn backend.app.main_multi_floor:app --host 0.0.0.0 --port 8000
```

### **Step 5: Verify System**
```powershell
# Check health endpoint
curl http://localhost:8000/api/health

# Check floor details
curl http://localhost:8000/api/floors

# Person count should now reflect detected people
```

### **Step 6: Multiple Floors with IP Cameras**

```powershell
# Floor 1 (Ground) - Camera 1
python -m cv.cv_service.worker_multi_floor --cam cam01 --url rtsp://CAM1_IP:PORT/STREAM --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# Floor 2 (Middle) - Camera 5
python -m cv.cv_service.worker_multi_floor --cam cam05 --url rtsp://CAM2_IP:PORT/STREAM --calib calib/cam05.json --redis redis://localhost:6379/0 --floor F2 --fps 5

# Floor 3 (Top) - Camera 9
python -m cv.cv_service.worker_multi_floor --cam cam09 --url rtsp://CAM3_IP:PORT/STREAM --calib calib/cam09.json --redis redis://localhost:6379/1 --floor F3 --fps 5

# Start API
uvicorn backend.app.main_multi_floor:app --port 8000

# Check all floors
curl http://localhost:8000/api/floors
# Expected: {"F1": count1, "F2": count2, "F3": count3, "total": total}
```

---

## 🐳 Docker Compose (If Docker Desktop is Running)

### **Start Demo Profile (Fake People, No Real Camera)**
```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
docker compose --profile demo up -d --build
# Opens http://localhost:5173 with simulated person detection
# Good for testing UI without real camera
```

### **Start CV Profile (Single Camera)**
```powershell
docker compose --profile cv up -d --build
# Runs CV worker in Docker container
# Requires: CAM01_URL in .env or --url parameter
```

### **Start Full System (All Profiles)**
```powershell
docker compose up -d --build
# Starts: PostgreSQL, Redis, API, Frontend, CV worker, Demo producer
# Opens: http://localhost:5173 (Frontend), http://localhost:8000 (API docs)
```

### **Stop Docker Services**
```powershell
# Stop temporarily (preserves data)
docker compose stop

# Full stop (removes containers)
docker compose down

# Full stop with volume removal
docker compose down -v
```

### **Docker Command Cheat Sheet:**
| Command | Description |
|---------|-------------|
| `docker compose up -d --build` | Start all services detached, rebuild images |
| `docker compose up -d` | Start all services detached (no rebuild) |
| `docker compose down` | Stop and remove containers, networks, volumes |
| `docker compose stop` | Stop running containers (preserves data/volumes) |
| `docker compose start` | Start previously stopped containers |
| `docker compose restart` | Restart all services |
| `docker compose ps` | List running containers |
| `docker compose logs -f` | Follow service logs (live) |
| `docker compose logs cv` | CV worker logs only |
| `docker compose exec cv sh` | Open shell in CV container |

---

## 🐍 Python Direct Commands

### **Single Floor, Laptop Camera:**
```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
```

### **Single Floor, IP Camera:**
```powershell
python -m cv.cv_service.worker_multi_floor --cam cam01 --url rtsp://192.168.1.50:8080/h264_stream --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
```

### **Multiple Floors (All at Once):**
```powershell
# Floor 1
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5 &

# Floor 2 (run in separate terminal)
python -m cv.cv_service.worker_multi_floor --cam cam05 --url 0 --calib calib/cam05.json --redis redis://localhost:6379/0 --floor F2 --fps 5 &

# Floor 3 (run in separate terminal)
python -m cv.cv_service.worker_multi_floor --cam cam09 --url 0 --calib calib/cam09.json --redis redis://localhost:6379/1 --floor F3 --fps 5 &
```

### **Start API Backend:**
```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
uvicorn backend.app.main_multi_floor:app --host 0.0.0.0 --port 8000
```

---

## 📁 File Structure - What Each File Does

```
/BE_Project_main/twin3d/
├── compose.yml              # Docker Compose configuration
├── .env                     # Environment variables (CAM01_URL, etc.)
├── .env.example             # Template with defaults
├── Makefile                 # Convenience commands (make up, make down, etc.)
├── README.md                # Project overview
├── compose.yml              # Docker service definitions
│
├── cv/
│   ├── cv_service/
│   │   ├── worker.py        # Original single-floor worker
│   │   ├── worker_multi_floor.py  # **NEW**: 3-floor worker
│   │   ├── calibrate.py     # Camera calibration tool
│   │   └── __init__.py      # Package init
│   ├── Dockerfile           # CV service Docker config
│   └── requirements.txt     # Python dependencies
│
├── backend/
│   ├── app/
│   │   ├── main.py          # Original single-floor FastAPI
│   │   ├── main_multi_floor.py  # **NEW**: 3-floor FastAPI
│   │   ├── alerts.py        # Zone alert engine
│   │   └── __init__.py
│   ├── Dockerfile           # Backend Docker config
│   └── requirements.txt     # FastAPI + dependencies
│
├── calib/
│   ├── cam01.json           # Homography matrix for camera 1
│   ├── cam02.json           # Homography matrix for camera 2
│   ├── cam03.json           # etc.
│   └── cam04.json           # (4 per floor × 3 floors = 12 total)
│
├── data/                    # Floor zone configurations (CREATE THESE)
│   ├── floor_F1.json        # Ground floor zones
│   ├── floor_F2.json        # Middle floor zones
│   └── floor_F3.json        # Top floor zones
│
└── docs/                    # Documentation
```

---

## 🔄 Running Workflows

### **Workflow 1: Quick Laptop Test (5 minutes)**
```powershell
# 1. Start worker
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# 2. Start API
uvicorn backend.app.main_multi_floor:app --port 8000

# 3. Verify
curl http://localhost:8000/api/health
curl http://localhost:8000/api/floors

# 4. Watch people detect in terminal
# Press Q to stop

# 5. Cleanup
# Ctrl+C in both terminals
```

### **Workflow 2: IP Camera Setup (15 minutes)**
```powershell
# 1. Get RTSP URL from phone camera app
#    - IP Webcam: Start Server → view URL
#    - Other apps: Check Settings → RTSP

# 2. Update .env
CAM01_URL=rtsp://192.168.1.50:8080/h264_stream

# 3. Start all 3 floor workers (3 terminals)
python -m cv.cv_service.worker_multi_floor --cam cam01 --url rtsp://192.168.1.50:8080/h264_stream --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
python -m cv.cv_service.worker_multi_floor --cam cam05 --url rtsp://192.168.1.50:8080/h264_stream --calib calib/cam05.json --redis redis://localhost:6379/0 --floor F2 --fps 5
python -m cv.cv_service.worker_multi_floor --cam cam09 --url rtsp://192.168.1.50:8080/h264_stream --calib calib/cam09.json --redis redis://localhost:6379/1 --floor F3 --fps 5

# 4. Start API
uvicorn backend.app.main_multi_floor:app --port 8000

# 5. Verify
curl http://localhost:8000/api/floors
# Should show person counts per floor

# 6. Test zone alerts
# Walk people into restricted zones → alerts appear in Redis

# 7. Stop
# Ctrl+C in all terminals
# Or: docker compose down (if using Docker)
```

### **Workflow 3: Docker Demo (No Camera Needed)**
```powershell
# 1. Start demo
docker compose --profile demo up -d --build

# 2. Open frontend
# http://localhost:5173

# 3. See simulated person detection
# People walk into red zones automatically

# 3. Stop when done
docker compose down
```

---

## ⚙️ Environment Configuration (.env)

### **Default .env Content:**
```env
# Building Configuration
BUILDING_ID=twin3d_001
BUILDING_NAME="100m_3floor"
FLOOR_COUNT=3
FLOOR_1_ID=F1
FLOOR_2_ID=F2
FLOOR_3_ID=F3
FLOOR_1_DIM="40,25"
FLOOR_2_DIM="40,25"
FLOOR_3_DIM="40,25"

# Camera Configuration
CAMERAS=cam01,cam02,cam03,cam04,cam05,cam06,cam07,cam08,cam09,cam10,cam11,cam12

# YOLO Configuration
YOLO_MODEL=yolov8n.pt
YOLO_IMGSZ=640
YOLO_CONF=0.35
YOLO_IOU=0.5
YOLO_TRACKER=bytetrack.yaml

# Performance
FPS_TARGET=5
STORE_INTERVAL_S=0.5

# Floor Zones (JSON strings - adjust per floor)
FLOOR_1_ZONES='[{"id":1,"name":"Entrance","type":"restricted","polygon":[0,0,40,0,40,25,0,25]},{"id":2,"name":"Exit","type":"restricted","polygon":[10,5,30,5,30,20,10,20]}]'
FLOOR_2_ZONES='[{"id":3,"name":"Stairwell","type":"restricted","polygon":[5,5,15,5,15,15,5,15]}]'
FLOOR_3_ZONES='[{"id":4,"name":"Meeting Room","type":"restricted","polygon":[0,0,40,0,40,25,0,25]}]'

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Camera URLs (set these to your RTSP URLs or 0 for laptop)
CAM01_URL=
CAM02_URL=
CAM03_URL=
CAM04_URL=
CAM05_URL=
CAM06_URL=
CAM07_URL=
CAM08_URL=
CAM09_URL=
CAM10_URL=
CAM11_URL=
CAM12_URL=
```

### **Set Laptop Camera:**
```env
CAM01_URL=0     # Use laptop built-in camera for floor F1
# Other CAMxx_URL= left empty or 0 as needed
```

### **Set IP Camera:**
```env
CAM01_URL=rtsp://192.168.1.50:8080/h264_stream
# Other cameras as needed
```

---

## 🛠️ Troubleshooting

### **Common Issues & Fixes:**

| Problem | Solution |
|---------|----------|
| **'version' not recognized (Docker)** | Ensure Docker Desktop is running: `open Docker.app` |
| **Camera not opening** | Use `0` for laptop, or check RTSP URL with VLC: `vlc --open-url RTSP_URL` |
| **No people detected** | - Calibrate camera: `python -m cv.cv_service.calibrate --image frame.jpg --world "0,0;40,0;40,25;0,25" --out calib/cam01.json`<br>- Check lighting<br>- Verify `--conf` threshold (try `0.30` instead of `0.35`) |
| **Redis connection error** | - Ensure Redis is running: `redis-server --daemonize yes`<br>- Or start with Docker: `docker run -d -p 6379:6379 redis:7`<br>- Check URL: `redis://localhost:6379/0` |
| **Person counts inaccurate** | - Re-calibrate camera<br>- Adjust `DEDUP_COOLDOWN` in worker code<br>- Ensure floor dimensions match calibration |
| **Zone alerts not triggering** | - Verify zone polygon coordinates in `data/floor_F1.json`<br>- Check person counts meet `max_occupancy` threshold<br>- Adjust zone cooldown in alerts.py |
| **FPS too low** | - Reduce `--fps` target (try `3` instead of `5`)`<br>- Use smaller `--imgsz` (try `416` instead of `640`)<br>- Lower `--conf` threshold |
| **People counted on wrong floor** | - Check `FLOOR_ORIGINS` in main_multi_floor.py<br>- Verify calibration homography matrix<br>- Ensure camera is perpendicular to floor |
| **Memory grows over time** | - Check stale removal logic (STALE_S = 3.0s)<br>- Verify Redis xadd maxlen settings<br>- Monitor with `docker stats` or `redis-cli DBSIZE` |

### **Redis Issues:**

| Error | Fix |
|-------|-----|
| `unknown command 'HELLO'` | Redis version too old → upgrade to Redis 7+ or use different client |
| `Connection refused` | Ensure Redis is running: `redis-server --daemonize yes` or start Docker |
| `READONLY` | Check Redis persistence settings, restart Redis |
| `Max clients reached` | Increase max clients or use connection pool |

### **YOLO Detection Issues:**

| Issue | Fix |
|-------|-----|
| **No detections** | - Check `--conf` threshold (lower to `0.30` or `0.25`)<br>- Ensure adequate lighting<br>- Verify camera sees full person (no occlusion)<br>- Try `--model yolov8s.pt` for better accuracy |
| **False positives** | - Increase `--conf` to `0.40` or `0.50`<br>- Adjust `--imgsz` to `640` or `800` |
| **Tracking breaks** | - Ensure ByteTrack config is correct (`bytetrack.yaml`)\n  - Check `track_buffer` setting\n  - Reduce frame processing rate (`--fps 3`) |
| **Memory leak** | - Monitor with `redis-cli DBSIZE`<br>- Check for stale person removal<br>- Restart worker every few hours if needed |

---

## 📊 System Monitoring

### **Check Person Counts:**
```powershell
# Health endpoint
curl http://localhost:8000/api/health

# Floor details
curl http://localhost:8000/api/floors
```

### **Check Redis State:**
```powershell
# List floor tracks
redis-cli KEYS "tracks:*"

# Check floor 1 count
redis-cli GET floor:F1:count

# View recent tracks
redis-cli LRANGE tracks:F1 0 -1
```

### **Check API Logs:**
```powershell
# API is running in background
# View: Ctrl+C to exit, or check nohup output

# Or restart cleanly:
# Ctrl+C, then:
uvicorn backend.app.main_multi_floor:app --host 0.0.0.0 --port 8000
```

### **Check Worker Status:**
```powershell
# Terminal where worker is running - look for:
# [Worker] Starting detection loop for camera cam01 at target 5.0 FPS...

# Or check it's alive:
ps aux | grep cv_service
```

---

## 🎯 Quick Command Reference

### **Start Single Floor (Laptop):**
```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
```

### **Start Single Floor (IP Camera):**
```powershell
python -m cv.cv_service.worker_multi_floor --cam cam01 --url rtsp://192.168.1.50:8080/h264_stream --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
```

### **Start API Backend:**
```powershell
cd C:\Users\abhij\OneDrive\source\BE_Project_main\twin3d
uvicorn backend.app.main_multi_floor:app --host 0.0.0.0 --port 8000
```

### **Check Health:**
```powershell
curl http://localhost:8000/api/health
```

### **Check Floors:**
```powershell
curl http://localhost:8000/api/floors
```

### **Stop Worker:**
- Press `Q` in camera window, or
- `Ctrl+C` in Python terminal

### **Stop API:**
- `Ctrl+C` in uvicorn terminal

### **Docker: Start Demo:**
```powershell
docker compose --profile demo up -d --build
```

### **Docker: Start Full:**
```powershell
docker compose up -d --build
```

### **Docker: Stop:**
```powershell
docker compose down
```

### **Docker: View Logs:**
```powershell
docker compose logs -f
docker compose logs cv -f
```

---

## 📞 Need Help?

**If you encounter issues:**

1. **Check this guide** - Most common problems are covered above
2. **Verify Redis is running** - This is the #1 issue
3. **Verify calibration** - Without proper homography, coordinates are wrong
4. **Check .env file** - Ensure CAM01_URL is set correctly
5. **Review logs** - `docker compose logs` or Python terminal output
6. **Start simple** - Test with laptop camera first, then add IP cameras

**Common Fix Sequence:**
```powershell
# 1. Verify Redis
redis-server --daemonize yes

# 2. Verify calibration exists
ls calib/cam01.json

# 3. Test with laptop camera first
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# 3. Add IP camera later
# Replace --url 0 with --url rtsp://...

# 4. Start API
uvicorn backend.app.main_multi_floor:app --port 8000

# 5. Verify
curl http://localhost:8000/api/health
```

---

## 🆘 Emergency Commands

| Situation | Command |
|-----------|---------|
| **Everything stuck** | `Ctrl+C` (multiple times) |
| **Worker won't stop** | `taskkill /IM python.exe /F` (PowerShell as Admin) |
| **Docker won't respond** | Restart Docker Desktop from Windows start menu |
| **Redis stuck** | `redis-cli SHUTDOWN` or restart Docker |
| **API won't start** | Check port 8000 is free: `netstat -ano | findstr :8000` |
| **Camera black screen** | Check camera index: try `1` or `2` instead of `0` |
| **Wrong floor counts** | Re-calibrate: `python -m cv.cv_service.calibrate` |

---

## 📚 Related Documentation

| File | Purpose |
|------|---------|
| `IP_Camera_Connection_Guide.md` | Full IP camera setup instructions |
| `IP_Camera_Quick_Reference.md` | One-page RTSP URL reference |
| `BE_Project_Commands.md` | Docker Compose command reference |
| `BUILDING_SPEC.md` | Building spec: 100m × 3 floors design |

---

*Documentation generated for BE_Project_main/twin3d system*
*Last updated: November 2026*
*System: 3-floor person detection with YOLOv8n + ByteTrack*