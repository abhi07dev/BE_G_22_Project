from pydantic import BaseModel, Field
from typing import Optional

class PositionCreate(BaseModel):
    gid: int = Field(..., description=Person ID)
    x: float = Field(..., ge=0, le=40, description=X coordinate)
    y: float = Field(..., ge=0, le=25, description=Y coordinate)
    cam_id: str = Field(..., description=Camera ID)
    conf: float = Field(..., ge=0, le=1, description=Confidence score)
    ts: float = Field(..., description=Timestamp)

class PositionInDB(BaseModel):
    ts: str
    cam_id: str
    gid: int
    x: float
    y: float
    conf: float

class PositionResponse(BaseModel):
    gid: int
    x: float
    y: float
    conf: float
    ts: str

