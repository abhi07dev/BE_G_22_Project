"""Zone alert rules (MVP: restricted-zone entry, occupancy limit)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional


def point_in_polygon(x: float, y: float, poly: list[list[float]]) -> bool:
    """Ray-casting point-in-polygon test.
    
    Returns True if point (x,y) is inside the polygon.
    Polygon is list of [x,y] vertices in order, closed (last vertex connects to first).
    """
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


@dataclass
class Zone:
    id: int
    name: str
    type: str  # "restricted", "open", "exit", "entrance"
    polygon: list[list[float]]
    max_occupancy: Optional[int] = None
    cooldown: float = 60.0  # seconds between same-zone alerts


class AlertEngine:
    """Evaluates people against zone rules and generates alerts."""
    
    def __init__(self, zones: list[Zone], cooldown: float = 60.0):
        self.zones = zones
        self.cooldown = cooldown
        self._last: dict[tuple, float] = {}
    
    def _due(self, key: tuple, now: float) -> bool:
        """Check if enough time has passed since last alert of this type.
        
        Args:
            key: Unique identifier for this alert type (e.g., (person_id, zone_id))
            now: Current time in seconds
        
        Returns:
            True if enough time has passed, False otherwise
        """
        if now - self._last.get(key, -1e12) >= self.cooldown:
            self._last[key] = now
            return True
        return False
    
    def evaluate(self, people: list[tuple[int, float, float]], 
                 now: float | None = None) -> list[dict]:
        """Evaluate people against all zones.
        
        Args:
            people: List of (person_id, x, y) tuples
            now: Current time in seconds (defaults to time.time())
        
        Returns:
            List of alert dicts with structure:
            {
                "id": int,  # assigned by caller
                "type": "zone_enter" | "occupancy_exceeded",
                "zone": str,
                "tid": int | None,
                "ts": float,
                "severity": "low" | "medium" | "high",
                "count": int | None  # only for occupancy_exceeded
            }
        """
        now = time.time() if now is None else now
        alerts: list[dict] = []
        
        for z in self.zones:
            # Find people inside this zone
            inside = [(pid, x, y) for pid, x, y in people 
                     if point_in_polygon(x, y, z.polygon)]
            
            # Zone entry alerts (restricted zones only)
            if z.type == "restricted":
                for pid, x, y in inside:
                    alert_key = (pid, z.id)
                    if self._due(alert_key, now):
                        alerts.append({
                            "id": None,  # Will be assigned by caller
                            "type": "zone_enter",
                            "zone": z.name,
                            "tid": pid,
                            "ts": now,
                            "severity": "high"
                        })
            
            # Occupancy exceeded alerts
            if z.max_occupancy and len(inside) > z.max_occupancy:
                occ_key = ("occ", z.id)
                if self._due(occ_key, now):
                    alerts.append({
                        "id": None,
                        "type": "occupancy_exceeded",
                        "zone": z.name,
                        "tid": None,
                        "ts": now,
                        "severity": "medium",
                        "count": len(inside)
                    })
        
        return alerts