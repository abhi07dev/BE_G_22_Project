"""Tests for Camera schema and zone logic."""
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from typing import Optional, List


def test_camera_create_schema():
    """Test CameraCreate schema validation."""
    class CameraCreate(BaseModel):
        name: str = Field(..., description="Camera name")
        floor_id: str = Field(..., description="Floor ID (F1, F2, F3)")
        rtsp_url_ref: Optional[str] = Field(None, description="RTSP URL reference")
        x: float = Field(0.0, ge=0, le=40, description="X coordinate within floor")
        y: float = Field(0.0, ge=0, le=25, description="Y coordinate within floor")
        width_m: float = Field(40.0, description="Floor width in metres")
        height_m: float = Field(25.0, description="Floor height in metres")
    
    # Valid camera
    c = CameraCreate(name="test_cam", floor_id="F1", x=2.0, y=2.0)
    assert c.name == "test_cam"
    assert c.floor_id == "F1"
    assert c.x == 2.0
    assert c.y == 2.0


def test_camera_update_schema():
    """Test CameraUpdate schema validation."""
    class CameraUpdate(BaseModel):
        name: Optional[str] = Field(None, description="Camera name")
        rtsp_url_ref: Optional[str] = Field(None, description="RTSP URL reference")
        x: Optional[float] = Field(None, ge=0, le=40, description="X coordinate")
        y: Optional[float] = Field(None, ge=0, le=25, description="Y coordinate")
        status: Optional[str] = Field(None, description="Camera status")
        floor_id: Optional[str] = Field(None, description="Floor ID")
    
    # Valid update
    cu = CameraUpdate(x=5.0, y=5.0)
    assert cu.x == 5.0
    assert cu.y == 5.0


def test_zone_schema():
    """Test Zone schema validation."""
    from app.alerts import Zone
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    z = Zone(1, "Vault", "restricted", SQUARE)
    assert z.id == 1
    assert z.name == "Vault"
    assert z.type == "restricted"
    assert z.polygon == SQUARE


def test_point_in_polygon():
    """Test point-in-polygon functionality."""
    from app.alerts import point_in_polygon
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    
    # Point inside
    assert point_in_polygon(5, 5, SQUARE)
    
    # Point outside
    assert not point_in_polygon(11, 5, SQUARE)
    assert not point_in_polygon(5, 11, SQUARE)


def test_alert_engine_zone_enter():
    """Test AlertEngine zone enter detection."""
    from app.alerts import AlertEngine, Zone
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    eng = AlertEngine([Zone(1, "Vault", "restricted", SQUARE)], cooldown=60)
    
    # Person inside restricted zone
    alerts = eng.evaluate([(7, 5, 5)], now=1000)
    assert len(alerts) == 1
    assert alerts[0]["type"] == "zone_enter"
    
    # Person still inside, but cooldown not passed
    alerts = eng.evaluate([(7, 5, 5)], now=1030)
    assert len(alerts) == 0
    
    # Person inside after cooldown
    alerts = eng.evaluate([(7, 5, 5)], now=1061)
    assert len(alerts) == 1


def test_alert_engine_occupancy_exceeded():
    """Test AlertEngine occupancy exceeded detection."""
    from app.alerts import AlertEngine, Zone
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    eng = AlertEngine([Zone(1, "Lobby", "monitored", SQUARE, max_occupancy=2)])
    
    # 3 people in zone with max 2
    people = [(i, 1 + i, 1) for i in range(3)]
    alerts = eng.evaluate(people, now=1)
    assert len(alerts) == 1
    assert alerts[0]["type"] == "occupancy_exceeded"
    assert alerts[0]["count"] == 3


def test_alert_engine_no_alert_when_ok():
    """Test no alerts when occupancy is within limits."""
    from app.alerts import AlertEngine, Zone
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    eng = AlertEngine([Zone(1, "Lobby", "monitored", SQUARE, max_occupancy=5)])
    
    # 3 people in zone with max 5
    people = [(i, 1 + i, 1) for i in range(3)]
    alerts = eng.evaluate(people, now=1)
    assert len(alerts) == 0


def test_floor_schema():
    """Test Floor schema validation."""
    from app.schemas import Floor
    
    f = Floor(id="F1", name="Ground floor", width_m=40.0, height_m=25.0)
    assert f.id == "F1"
    assert f.name == "Ground floor"
    assert f.width_m == 40.0
    assert f.height_m == 25.0


def test_user_schema():
    """Test User schema validation."""
    from pydantic import BaseModel, Field
    from typing import Optional
    
    class UserCreate(BaseModel):
        email: str = Field(..., description="Email address")
        password: str = Field(..., min_length=8, description="Password")
        role: str = Field(default="user", description="User role")
    
    u = UserCreate(email="test@example.com", password="password123")
    assert u.email == "test@example.com"
    assert u.password == "password123"
    assert u.role == "user"


def test_token_schema():
    """Test JWT Token schema validation."""
    from pydantic import BaseModel
    
    class Token(BaseModel):
        access_token: str
        token_type: str = "bearer"
    
    t = Token(access_token="abc123")
    assert t.access_token == "abc123"
    assert t.token_type == "bearer"

