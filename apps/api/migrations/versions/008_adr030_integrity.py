"""Add dataset traceability and RevisionAlerta integrity fields.

Revision ID: 008_adr030_integrity
Revises: 007_runtime_pending
"""

import hashlib
import json
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "008_adr030_integrity"
down_revision: str | None = "007_runtime_pending"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    revision_columns = {
        column["name"] for column in inspector.get_columns("revision_alerta")
    }
    dataset_columns = {
        column["name"] for column in inspector.get_columns("conjuntos_datos")
    }
    if {"previous_hash", "integrity_hash"} - revision_columns:
        with op.batch_alter_table("revision_alerta") as batch:
            if "previous_hash" not in revision_columns:
                batch.add_column(
                    sa.Column("previous_hash", sa.String(64), nullable=True)
                )
            if "integrity_hash" not in revision_columns:
                batch.add_column(
                    sa.Column("integrity_hash", sa.String(64), nullable=True)
                )
    if "trace_id" not in dataset_columns:
        with op.batch_alter_table("conjuntos_datos") as batch:
            batch.add_column(sa.Column("trace_id", sa.String(100), nullable=True))

    rows = list(
        bind.execute(
            sa.text(
                "SELECT id, alerta_id, estado_anterior, estado_nuevo, actor, observacion, trace_id, correlation_id, previous_hash, integrity_hash FROM revision_alerta ORDER BY id"
            )
        )
    )
    previous_hash = None
    for row in rows:
        if row.integrity_hash:
            previous_hash = row.integrity_hash
            continue
        payload = json.dumps(
            {
                "alerta_id": row.alerta_id,
                "estado_anterior": row.estado_anterior,
                "estado_nuevo": row.estado_nuevo,
                "actor": row.actor,
                "observacion": row.observacion,
                "trace_id": row.trace_id,
                "correlation_id": row.correlation_id,
                "previous_hash": previous_hash,
            },
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
        integrity_hash = hashlib.sha256(payload.encode()).hexdigest()
        bind.execute(
            sa.text(
                "UPDATE revision_alerta SET previous_hash = :previous_hash, integrity_hash = :integrity_hash WHERE id = :id"
            ),
            {
                "previous_hash": previous_hash,
                "integrity_hash": integrity_hash,
                "id": row.id,
            },
        )
        previous_hash = integrity_hash


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    dataset_columns = {
        column["name"] for column in inspector.get_columns("conjuntos_datos")
    }
    revision_columns = {
        column["name"] for column in inspector.get_columns("revision_alerta")
    }
    if "trace_id" in dataset_columns:
        with op.batch_alter_table("conjuntos_datos") as batch:
            batch.drop_column("trace_id")
    removable = [
        name for name in ("integrity_hash", "previous_hash") if name in revision_columns
    ]
    if removable:
        with op.batch_alter_table("revision_alerta") as batch:
            for name in removable:
                batch.drop_column(name)
