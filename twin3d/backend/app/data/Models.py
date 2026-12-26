"""SQLAlchemy ORM models for the Twin3D backend."""

from .base import metadata

# Cameras table
cameras = sqlalchemy.Table(
    "cameras",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("name", sqlalchemy.String(50), nullable=False, unique=True),
    sqlalchemy.Column("rtsp_url_ref", sqlalchemy.Text, nullable=True),
    sqlalchemy.Column("floor_id", sqlalchemy.String(20), nullable=True),
    sqlalchemy.Column("status", sqlalchemy.String(20), default="offline"),
    sqlalchemy.Column("last_seen", sqlalchemy.DateTime, nullable=True),
    sqlalchemy.Column("calib_path", sqlalchemy.String(255), nullable=True),
)

# Floors table
floors = sqlalchemy.Table(
    "floors",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.String(20), primary_key=True),
    sqlalchemy.Column("name", sqlalchemy.String(50), nullable=False),
    sqlalchemy.Column("width_m", sqlalchemy.Float, nullable=False, default=40.0),
    sqlalchemy.Column("height_m", sqlalchemy.Float, nullable=False, default=25.0),
    sqlalchemy.Column("model_url", sqlalchemy.Text, nullable=True),
)

# Zones table
zones = sqlalchemy.Table(
    "zones",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("floor_id", sqlalchemy.String(20), nullable=False),
    sqlalchemy.Column("name", sqlalchemy.String(50), nullable=False),
    sqlalchemy.Column("polygon", sqlalchemy.JSON, nullable=False),
    sqlalchemy.Column("type", sqlalchemy.String(20), nullable=False),
    sqlalchemy.Column("max_occupancy", sqlalchemy.Integer, nullable=True),
)

# Positions table (partitioned by day)
positions = sqlalchemy.Table(
    "positions",
    metadata,
    sqlalchemy.Column("ts", sqlalchemy.DateTime, nullable=False),
    sqlalchemy.Column("cam_id", sqlalchemy.String(20), nullable=False),
    sqlalchemy.Column("gid", sqlalchemy.Integer, nullable=False),
    sqlalchemy.Column("x", sqlalchemy.Float, nullable=False),
    sqlalchemy.Column("y", sqlalchemy.Float, nullable=False),
    sqlalchemy.Column("conf", sqlalchemy.Float, nullable=False),
)

# Alerts table
alerts = sqlalchemy.Table(
    "alerts",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("ts", sqlalchemy.DateTime, nullable=False),
    sqlalchemy.Column("type", sqlalchemy.String(50), nullable=False),
    sqlalchemy.Column("zone_id", sqlalchemy.Integer, nullable=True),
    sqlalchemy.Column("gid", sqlalchemy.Integer, nullable=True),
    sqlalchemy.Column("severity", sqlalchemy.String(20), nullable=False),
    sqlalchemy.Column("status", sqlalchemy.String(20), default="open"),
    sqlalchemy.Column("payload", sqlalchemy.JSON, nullable=True),
)

# Users table
users = sqlalchemy.Table(
    "users",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("email", sqlalchemy.String(100), nullable=False, unique=True),
    sqlalchemy.Column("password_hash", sqlalchemy.String(255), nullable=False),
    sqlalchemy.Column("role", sqlalchemy.String(20), nullable=False),
)

# Audit log table
audit_log = sqlalchemy.Table(
    "audit_log",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("ts", sqlalchemy.DateTime, nullable=False, default=datetime.utcnow),
    sqlalchemy.Column("user_id", sqlalchemy.Integer, nullable=True),
    sqlalchemy.Column("action", sqlalchemy.String(100), nullable=False),
    sqlalchemy.Column("detail", sqlalchemy.JSON, nullable=True),
)