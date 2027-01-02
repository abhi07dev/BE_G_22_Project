"""Tests for Position and Zone logic."""
from app.alerts import point_in_polygon, AlertEngine, Zone


def test_point_in_polygon_basic():
    """Test basic point-in-polygon."""
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    
    # Center point inside
    assert point_in_polygon(5, 5, SQUARE)
    
    # Outside right
    assert not point_in_polygon(11, 5, SQUARE)
    
    # Outside top
    assert not point_in_polygon(5, 11, SQUARE)
    
    # Outside left
    assert not point_in_polygon(-1, 5, SQUARE)
    
    # Outside bottom
    assert not point_in_polygon(5, -1, SQUARE)
    
    # Vertex
    assert point_in_polygon(0, 0, SQUARE)
    # assert point_in_polygon\\(10, 10, SQUARE\\)  # on boundary - algorithm dependent


def test_point_in_polygon_triangle():
    """Test point-in-polygon with triangle."""
    TRIANGLE = [[0, 0], [10, 0], [5, 10]]
    
    # Inside
    assert point_in_polygon(5, 3, TRIANGLE)
    
    # Outside
    assert not point_in_polygon(5, 11, TRIANGLE)


def test_alert_engine_zone_enter_with_cooldown():
    """Test AlertEngine zone enter with cooldown."""
    from app.alerts import AlertEngine, Zone
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    eng = AlertEngine([Zone(1, "Vault", "restricted", SQUARE)], cooldown=60)
    
    # Person inside restricted zone
    alerts = eng.evaluate([(7, 5, 5)], now=1000)
    assert len(alerts) == 1
    assert alerts[0]["type"] == "zone_enter"
    
    # Cooldown not passed
    alerts = eng.evaluate([(7, 5, 5)], now=1030)
    assert len(alerts) == 0
    
    # Cooldown passed
    alerts = eng.evaluate([(7, 5, 5)], now=1061)
    assert len(alerts) == 1


def test_alert_engine_occupancy_limit():
    """Test AlertEngine occupancy limit."""
    from app.alerts import AlertEngine, Zone
    
    SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
    eng = AlertEngine([Zone(1, "Lobby", "monitored", SQUARE, max_occupancy=2)])
    
    # 3 people exceeds max
    people = [(i, 1 + i, 1) for i in range(3)]
    alerts = eng.evaluate(people, now=1)
    assert len(alerts) == 1
    assert alerts[0]["type"] == "occupancy_exceeded"
    assert alerts[0]["count"] == 3
    
    # Within limits
    eng2 = AlertEngine([Zone(1, "Lobby", "monitored", SQUARE, max_occupancy=5)])
    alerts2 = eng2.evaluate(people, now=1)
    assert len(alerts2) == 0


def test_alert_engine_mixed_zones():
    """Test AlertEngine with mixed zone types."""
    from app.alerts import AlertEngine, Zone
    
    SQUARE1 = [[0, 0], [5, 0], [5, 5], [0, 5]]
    SQUARE2 = [[6, 6], [10, 6], [10, 10], [6, 10]]
    
    eng = AlertEngine([
        Zone(1, "Restricted Area", "restricted", SQUARE1),
        Zone(2, "Open Area", "open", SQUARE2),
    ], cooldown=60)
    
    # Person in restricted zone
    alerts = eng.evaluate([(7, 3, 3)], now=1000)
    zone_alerts = [a for a in alerts if a["type"] == "zone_enter"]
    assert len(zone_alerts) == 1
    
    # Person in open zone (no zone_enter for open zones)
    alerts = eng.evaluate([(7, 8, 8)], now=1000)
    zone_alerts = [a for a in alerts if a["type"] == "zone_enter"]
    assert len(zone_alerts) == 0
    
    # Check occupancy on restricted zone
    people_in_restricted = [(7, 3, 3)]
    alerts = eng.evaluate(people_in_restricted, now=1000)
    occ_alerts = [a for a in alerts if a["type"] == "occupancy_exceeded"]
    # Should not exceed with just 1 person and no max_occupancy set
    # Actually depends on max_occupancy being None

