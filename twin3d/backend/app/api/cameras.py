from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...database import get_db
from ...schemas import CameraCreate, CameraInDB, CameraUpdate
from ...models import cameras

router = APIRouter(prefix="/cameras", tags=["cameras"])

@router.post("/", response_model=CameraInDB, status_code=status.HTTP_201_CREATED)
async def create_camera(camera: CameraCreate, db: Session = Depends(get_db)):
    # Check if camera already exists
    existing = db.query(cameras).filter(cameras.c.name == camera.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Camera already exists")
    # Insert new camera
    db.execute(cameras.insert().values(**camera.dict()))
    db.commit()
    return camera

@router.get("/", response_model=list[CameraInDB])
async def list_cameras(db: Session = Depends(get_db)):
    return db.query(cameras).all()

@router.get("/{camera_id}", response_model=CameraInDB)
async def get_camera(camera_id: int, db: Session = Depends(get_db)):
    cam = db.query(cameras).filter(cameras.c.id == camera_id).first()
    if not cam:
        raise HTTPException(status_code=404, detail="Camera not found")
    return cam
