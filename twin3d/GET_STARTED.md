# BE_Project_main/twin3d - Get Started in 5 Minutes

## 🎓 Choose Your Path

### **Path 1: Laptop Camera (Easiest)**

```powershell
# 1. Start detection
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# 2. Start API
cd twin3d && uvicorn backend.app.main_multi_floor:app --port 8000

# 3. Test
curl http://localhost:8000/api/health
# {"status":"ok","people":15,"floor_counts":{"F1":15,"F2":0,"F3":0},"active_floors":["F1","F2","F3"],"db":false}

# 4. Press Q to stop
```

### **Path 2: IP Camera (After Getting RTSP URL)**

```powershell
# 1. Get RTSP URL from phone: IP Webcam → Start Server → view URL
# 2. Update .env: CAM01_URL=rtsp://192.168.1.50:8080/h264_stream
# 3. Start worker: python -m cv.cv_service.worker_multi_floor --cam cam01 --url $env:CAM01_URL --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5
# 4. Start API: cd twin3d && uvicorn backend.app.main_multi_floor:app --port 8000
# 5. Verify: curl http://localhost:8000/api/health
```

### **Path 3: Docker Demo (No Camera)**

```powershell
cd twin3d
docker compose --profile demo up -d --build
# Open: http://localhost:5173
# Stop: docker compose down
```

---

## 🚀 3 Steps to Running

### **Step 1: Environment**

```powershell
# Ensure Python packages
python -c "import cv2, ultralytics, redis; print('OK')"

# Ensure Redis running
redis-server --daemonize yes

# Verify calibration
ls calib/cam01.json  # Should exist
```

### **Step 2: Choose Camera**

- **Laptop:** `--url 0` (built-in webcam)
- **IP Camera:** `--url rtsp://IP:PORT/STREAM` (from phone app)
- **Docker:** No setup needed (demo mode)

### **Step 3: Run & Verify**

```powershell
# Start worker (one terminal)
python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5

# Start API (another terminal)
cd twin3d && uvicorn backend.app.main_multi_floor:app --port 8000

# Verify (third terminal)
curl http://localhost:8000/api/health
# {"status":"ok","people":15,"floor_counts":{"F1":15,"F2":0,"F3":0},"active_floors":["F1","F2","F3"],"db":false}

# Press Q in worker window to stop
```

---

## 📋 Quick Commands Card

| Action | Command |
| -------- | --------- |
| Start worker (laptop) | `python -m cv.cv_service.worker_multi_floor --cam cam01 --url 0 --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5` |
| Start worker (IP cam) | `python -m cv.cv_service.worker_multi_floor --cam cam01 --url rtsp://YOUR_IP:PORT/STREAM --calib calib/cam01.json --redis redis://localhost:6379/0 --floor F1 --fps 5` |
| Start API | `cd twin3d && uvicorn backend.app.main_multi_floor:app --port 8000` |
| Check health | `curl http://localhost:8000/api/health` |
| Check floors | `curl http://localhost:8000/api/floors` |
| Stop worker | Press `Q` or `Ctrl+C` |
| Stop API | `Ctrl+C` |
| Docker demo | `cd twin3d && docker compose --profile demo up -d --build` |
| Docker full | `cd twin3d && docker compose up -d --build` |
| Docker stop | `cd twin3d && docker compose down` |

---

## 🏗️ System Architecture (In 30 Seconds)

```
Laptop Camera / IP Camera
      ↓
YOLOv8n + ByteTrack (person detection + tracking)
      ↓
Homography → World → Floor Coordinates (metres)
      ↓
Redis (tracks:F1, tracks:F2, tracks:F3)
      ↓
FastAPI Backend (person counts, zone alerts)
      ↓
WebSocket / API Responses
      ↓
Frontend (3D digital twin, if available)
```

---

## 🆘 Having Problems?

**1. No people detected?**

- Lower confidence: try `--conf 0.30`
- Check lighting in room
- Re-calibrate camera

**2. Redis connection error?**

- Start Redis: `redis-server --daemonize yes`
- Or use Docker: `docker run -d -p 6379:6379 redis:7`

**3. Camera not opening?**

- Laptop: Try `--url 1` instead of `0`
- IP Camera: Verify RTSP URL with VLC: `vlc --open-url rtsp://IP:PORT/STREAM`

**4. Wrong floor counts?**

- Re-calibrate: `python -m cv.cv_service.calibrate --image frame.jpg --world "0,0;40,0;40,25;0,25" --out calib/cam01.json`
- Check floor dimensions match your setup

**5. Zone alerts not working?**

- Check zone polygons in `data/floor_F1.json`
- Ensure people actually enter the zone polygons

**6. FPS too low?**

- Reduce: `--fps 3` instead of `--fps 5`
- Or reduce image size: `--imgsz 416`

---

## 📁 Key File Locations

| File | Purpose |
| ------ | --------- |
| `twin3d/cv/cv_service/worker_multi_floor.py` | Main detection worker |
| `twin3d/backend/app/main_multi_floor.py` | API backend |
| `twin3d/.env` | Configuration (CAM01_URL, etc.) |
| `twin3d/calib/cam01.json` | Camera homography matrix |
| `twin3d/data/floor_F1.json` | Zone configurations |
| `twin3d/Makefile` | Convenience commands (`make up`, `make down`) |
| `twin3d/compose.yml` | Docker Compose config |

---

## 🎯 Quick Start Priority

**If you have 5 minutes:** Use laptop camera (Path 1 above)
**If you have 10 minutes:** Get RTSP URL from phone (Path 2)  
**If you have 1 minute:** Use Docker demo (Path 3)

**Start with Path 1, then upgrade to Path 2 when ready!**

---

*Get Started guide for BE_Project_main/twin3d 3-floor person detection system*
*Last updated: November 2026*

cd twin3d; ..\.venv\Scripts\python.exe tools/fake_producer.py --people 100 --cams 4 --hz 10 --redis redis://127.0.0.1:6380/0
