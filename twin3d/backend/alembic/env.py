import asyncio
import os
import sys

# Add the backend directory to sys.path so we can import app modules
backend_dir = os.path.dirname(os.path.dirname(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

this_file = __file__
sys.path.insert(0, os.path.dirname(this_file))

from backend.app.data.base import Base

if context.is_offline_mode():
    print(" Offline mode not supported yet")
    sys.exit(1)
else:
    config.set_main_option("sqlalchemy.url", "postgresql://twin:Pass@123@localhost/twin")

# add model metadata here for 'autogenerate'
target_metadata = Base.metadata
"