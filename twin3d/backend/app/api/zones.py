from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...database import get_db
from ...schemas import ZoneCreate, ZoneInDB, Zone
from ...models import zones

router = APIRouter(prefix="/zones", tags=["zones"])

@router.post("/", response_model=ZoneInDB, status_code=status.HTTP_201_CREATED)
async def create_zone(zone: ZoneCreate, db: Session = Depends(get_db)):
    # Check if zone already exists
    existing = db.query(zones).filter(zones.c.name == zone.name, zones.c.floor_id == zone.floor_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Zone already exists")
    # Insert new zone
    db.execute(zones.insert().values(**zone.dict()))
    db.commit()
    return zone

@router.get("/", response_model=list[ZoneInDB])
async def list_zones(db: Session = Depends(get_db)):
    return db.query(zones).all()

@router.get("/{zone_id}", response_model=ZoneInDB)
async def get_zone(zone_id: int, db: Session = Depends(get_db)):
    zone = db.query(zones).filter(zones.c.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    return zone
