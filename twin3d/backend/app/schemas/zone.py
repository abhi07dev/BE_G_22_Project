from pydantic import BaseModel, Field
from typing import Optional, List, Dict

class Zone(BaseModel):
    id: int
    name: str = Field(..., description=Zone name)
    type: str = Field(..., description=Zone type: restricted, open, exit, entrance)
    polygon: List[List[float]] = Field(..., description=Polygon vertices [x, y])
    max_occupancy: Optional[int] = Field(None, description=Maximum occupancy limit)
    cooldown: float = Field(60.0, description=Cooldown seconds between alerts)

class ZoneCreate(BaseModel):
    name: str = Field(..., description=Zone name)
    type: str = Field(..., description=Zone type)
    polygon: List[List[float]] = Field(..., description=Polygon vertices)
    max_occupancy: Optional[int] = Field(None, description=Max occupancy)

class ZoneInDB(Zone):
    id: int

class ZoneResponse(BaseModel):
    id: int
    name: str
    type: str
    polygon: List[List[float]]
    max_occupancy: Optional[int] = None
    current_occupancy: int = 0
