"""Persist scoped inventory read audit evidence."""

import sqlalchemy as sa
from alembic import op

revision = "016_inventory_read_audit"
down_revision = "015_api_idempotency"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "inventario_actual",
        sa.Column("periodo", sa.String(length=80), nullable=True),
    )
    op.create_table(
        "auditoria_lectura_inventario",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("actor", sa.String(length=120), nullable=False),
        sa.Column("centros_autorizados", sa.JSON(), nullable=False),
        sa.Column("accion", sa.String(length=40), nullable=False),
        sa.Column("resultado", sa.String(length=40), nullable=False),
        sa.Column("inventario_id", sa.Integer(), nullable=True),
        sa.Column("trace_id", sa.String(length=100), nullable=False),
        sa.Column("leido_en", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("integrity_hash", sa.String(length=64), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("auditoria_lectura_inventario")
    op.drop_column("inventario_actual", "periodo")
