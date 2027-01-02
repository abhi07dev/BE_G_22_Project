from pydantic import BaseModel, Field
from typing import Optional, List

class Alert(BaseModel):
    id: int
    ts: float = Field(..., description=Alert timestamp)
    type: str = Field(..., description=Alert type: zone_enter, occupancy_exceeded, camera_offline)
    zone: str = Field(..., description=Zone name)
    gid: Optional[int] = Field(None, description=Person ID)
    severity: str = Field(..., description=Severity: low, medium, high)
    status: str = Field(default=open, description=Alert status)
    payload: Optional[Dict] = Field(None, description=Additional data)

class AlertCreate(BaseModel):
    alert_type: str = Field(..., description=Type of alert)
    zone: str = Field(..., description=Zone name)
    person_id: Optional[int] = Field(None, description=Person ID)
    severity: str = Field(..., description=Severity)

class AlertResponse(BaseModel):
    id: int
    ts: float
    type: str
    zone: str
    gid: Optional[int]
    severity: str
    status: str
    payload: Optional[Dict] = None

class AlertList(BaseModel):
    alerts: List[AlertResponse]
    total: int

