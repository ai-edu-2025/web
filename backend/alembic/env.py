import sys
import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# Make sure the backend package is importable when running alembic from the
# backend directory (or from a subdirectory).
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Import application models so autogenerate can detect schema changes.
from models import Base  # noqa: E402  (import after sys.path tweak)

# Derive a synchronous psycopg2 URL from the async asyncpg URL stored in
# application settings.  Alembic uses a regular sync engine, so we swap the
# driver prefix.
from config import settings  # noqa: E402

_async_url: str = settings.DATABASE_URL
# Replace asyncpg driver with psycopg2 for sync Alembic use.
_sync_url: str = _async_url.replace(
    "postgresql+asyncpg://", "postgresql+psycopg2://"
).replace(
    "postgresql+asyncpg+", "postgresql+psycopg2+"
)

# ---------------------------------------------------------------------------
# Alembic Config object — provides access to values in alembic.ini.
# ---------------------------------------------------------------------------
config = context.config

# Override the ini-file URL with the one derived from app settings so we have
# a single source of truth.
config.set_main_option("sqlalchemy.url", _sync_url)

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate support.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (no live DB connection required)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode (requires a live DB connection)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
