"""SQLAlchemy base model for all database tables."""

from sqlalchemy import MetaData

# Create a metadata object that will hold all table definitions
metadata = MetaData()

# Naming convention for consistent constraint names
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(referred_table_name)s_%(referred_column_name)s",
    "pk": "pk_%(table_name)s",
}

metadata.naming_convention = convention