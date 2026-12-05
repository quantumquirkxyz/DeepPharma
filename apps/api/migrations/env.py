import os
from logging.config import fileConfig

import sqlalchemy as sa
from alembic import context
from sqlalchemy import MetaData, String, Table, engine_from_config, inspect, pool

from app import models  # noqa: F401
from app.database import Base

VERSION_NUM_LENGTH = 255
VERSION_TABLE = "alembic_version"

config = context.config
database_url = os.getenv("DATABASE_URL")
if database_url:
    config.set_main_option("sqlalchemy.url", database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _prepare_version_table(connection) -> None:
    """Keep Alembic's revision storage wide enough for repository revision IDs."""
    inspector = inspect(connection)
    if VERSION_TABLE not in inspector.get_table_names():
        Table(
            VERSION_TABLE,
            MetaData(),
            sa.Column("version_num", String(VERSION_NUM_LENGTH), nullable=False),
            sa.PrimaryKeyConstraint("version_num", name=f"{VERSION_TABLE}_pkc"),
        ).create(connection)
        return

    if connection.dialect.name == "postgresql":
        column = next(
            column
            for column in inspector.get_columns(VERSION_TABLE)
            if column["name"] == "version_num"
        )
        length = getattr(column["type"], "length", None)
        if length is not None and length < VERSION_NUM_LENGTH:
            connection.exec_driver_sql(
                "ALTER TABLE alembic_version ALTER COLUMN version_num TYPE VARCHAR(255)"
            )


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        version_table=VERSION_TABLE,
    )
    context.get_context()._version = Table(
        VERSION_TABLE,
        MetaData(),
        sa.Column("version_num", String(VERSION_NUM_LENGTH), nullable=False),
        sa.PrimaryKeyConstraint("version_num", name=f"{VERSION_TABLE}_pkc"),
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        _prepare_version_table(connection)
        # Commit bootstrap DDL so Alembic can manage its own migration transaction.
        if connection.in_transaction():
            connection.commit()
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table=VERSION_TABLE,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
