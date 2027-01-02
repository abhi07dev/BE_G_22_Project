from pydantic import BaseModel, Field
from typing import Optional, List

class Floor(BaseModel):
    id: str = Field(..., description='Floor ID')
    name: str = Field(..., description='Floor name')
    width_m: float = Field(40.0, ge=0, description='Width in metres')
    height_m: float = Field(25.0, ge=0, description='Height in metres')

class FloorCreate(BaseModel):
    name: str = Field(..., description='Floor name')
    width_m: float = Field(40.0, ge=0, description='Width in metres')
    height_m: float = Field(25.0, ge=0, description='Height in metres')

class FloorResponse(BaseModel):
    id: str
    name: str
    width_m: float
    height_m: float
    person_count: int = 0
    zones: List[dict] = []

class FloorSummary(BaseModel):
    id: str
    name: str
    width_m: float
    height_m: float
    person_count: int

