from pydantic import BaseModel, Field
from typing import Optional, List

class CameraCreate(BaseModel):
    name: str = Field(..., description='Camera name')
    floor_id: str = Field(..., description='Floor ID (F1, F2, F3)')
    rtsp_url_ref: Optional[str] = Field(None, description='RTSP URL reference')
    x: float = Field(0.0, ge=0, le=40, description='X coordinate within floor')
    y: float = Field(0.0, ge=0, le=25, description='Y coordinate within floor')

class CameraUpdate(BaseModel):
    name: Optional[str] = Field(None, description='Camera name')
    rtsp_url_ref: Optional[str] = Field(None, description='RTSP URL reference')
    x: Optional[float] = Field(None, ge=0, le=40, description='X coordinate')
    y: Optional[float] = Field(None, ge=0, le=25, description='Y coordinate')
    status: Optional[str] = Field(None, description='Camera status')
    floor_id: Optional[str] = Field(None, description='Floor ID')

class CameraInDB(BaseModel):
    id: int
    name: str
    rtsp_url_ref: Optional[str] = None
    floor_id: str
    status: str = 'offline'
    last_seen: Optional[str] = None
    calib_path: Optional[str] = None

class CameraResponse(BaseModel):
    id: int
    name: str
    floor_id: str
    status: str
    x: float
    y: float
    confidence: Optional[float] = None
