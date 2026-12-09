"""Protect inventory history and add optimistic concurrency fields.

Revision ID: 009_inventory_immutability_concurrency
Revises: 008_adr030_integrity
"""

import hashlib
import json
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "009_inventory_immutability_concurrency"
down_revision: str | None = "008_adr030_integrity"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _hash(row: sa.Row, previous_hash: str | None) -> str:
    payload = json.dumps(
        {
            "inventario_id": row.inventario_id,
            "stock_anterior": row.stock_anterior,
            "stock_nuevo": row.stock_nuevo,
            "fuente": row.fuente,
            "actor": row.actor,
            "trace_id": row.trace_id,
            "previous_hash": previous_hash,
        },
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.alter_column(
            "alembic_version",
            "version_num",
            existing_type=sa.String(length=32),
            type_=sa.String(length=64),
            existing_nullable=False,
        )
    inspector = sa.inspect(bind)
    inventory_columns = {
        column["name"] for column in inspector.get_columns("inventario_actual")
    }
    history_columns = {
        column["name"] for column in inspector.get_columns("registro_inventario")
    }
    dataset_columns = {
        column["name"] for column in inspector.get_columns("conjuntos_datos")
    }

    if "version" not in inventory_columns:
        with op.batch_alter_table("inventario_actual") as batch:
            batch.add_column(
                sa.Column("version", sa.Integer(), nullable=True, server_default="1")
            )
        bind.execute(
            sa.text("UPDATE inventario_actual SET version = 1 WHERE version IS NULL")
        )
        with op.batch_alter_table("inventario_actual") as batch:
            batch.alter_column("version", nullable=False, server_default="1")

    additions = {
        "previous_hash": sa.String(64),
        "integrity_hash": sa.String(64),
    }
    missing = [name for name in additions if name not in history_columns]
    if missing:
        with op.batch_alter_table("registro_inventario") as batch:
            for name in missing:
                batch.add_column(sa.Column(name, additions[name], nullable=True))

    rows = list(
        bind.execute(
            sa.text(
                "SELECT id, inventario_id, stock_anterior, stock_nuevo, fuente, actor, trace_id, previous_hash, integrity_hash "
                "FROM registro_inventario ORDER BY id"
            )
        )
    )
    previous_hash = None
    for row in rows:
        integrity_hash = row.integrity_hash or _hash(row, previous_hash)
        bind.execute(
            sa.text(
                "UPDATE registro_inventario SET previous_hash = :previous_hash, integrity_hash = :integrity_hash WHERE id = :id"
            ),
            {
                "previous_hash": previous_hash,
                "integrity_hash": integrity_hash,
                "id": row.id,
            },
        )
        previous_hash = integrity_hash

    if "idempotency_key" not in dataset_columns:
        with op.batch_alter_table("conjuntos_datos") as batch:
            batch.add_column(
                sa.Column("idempotency_key", sa.String(160), nullable=True)
            )
    inspector = sa.inspect(bind)
    indexes = {index["name"] for index in inspector.get_indexes("conjuntos_datos")}
    if "uq_conjuntos_datos_idempotency_key" not in indexes:
        op.create_index(
            "uq_conjuntos_datos_idempotency_key",
            "conjuntos_datos",
            ["idempotency_key"],
            unique=True,
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.alter_column(
            "alembic_version",
            "version_num",
            existing_type=sa.String(length=64),
            type_=sa.String(length=32),
            existing_nullable=False,
        )
    inspector = sa.inspect(bind)
    indexes = {index["name"] for index in inspector.get_indexes("conjuntos_datos")}
    if "uq_conjuntos_datos_idempotency_key" in indexes:
        op.drop_index(
            "uq_conjuntos_datos_idempotency_key", table_name="conjuntos_datos"
        )
    if "idempotency_key" in {
        column["name"] for column in sa.inspect(bind).get_columns("conjuntos_datos")
    }:
        with op.batch_alter_table("conjuntos_datos") as batch:
            batch.drop_column("idempotency_key")
    for name in ("integrity_hash", "previous_hash"):
        if name in {
            column["name"]
            for column in sa.inspect(bind).get_columns("registro_inventario")
        }:
            with op.batch_alter_table("registro_inventario") as batch:
                batch.drop_column(name)
    if "version" in {
        column["name"] for column in sa.inspect(bind).get_columns("inventario_actual")
    }:
        with op.batch_alter_table("inventario_actual") as batch:
            batch.drop_column("version")
