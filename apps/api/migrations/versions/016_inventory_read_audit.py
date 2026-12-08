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
    for column in (
        sa.Column("periodo", sa.String(length=80), nullable=True),
        sa.Column("version", sa.Integer(), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=True),
    ):
        op.add_column("registro_inventario", column)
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
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("REVOKE UPDATE, DELETE ON auditoria_lectura_inventario FROM PUBLIC")
        op.execute(
            """
CREATE OR REPLACE FUNCTION dp_inventory_read_audit_append_only()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION
    'auditoria_lectura_inventario es append-only: UPDATE/DELETE no permitido'
    USING ERRCODE = '55000';
END $$;
"""
        )
        op.execute(
            """
CREATE TRIGGER dp_inventory_read_audit_append_only_guard
BEFORE UPDATE OR DELETE ON auditoria_lectura_inventario
FOR EACH ROW EXECUTE FUNCTION dp_inventory_read_audit_append_only()
"""
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(
            "DROP TRIGGER IF EXISTS dp_inventory_read_audit_append_only_guard "
            "ON auditoria_lectura_inventario"
        )
        op.execute("DROP FUNCTION IF EXISTS dp_inventory_read_audit_append_only()")
    op.drop_table("auditoria_lectura_inventario")
    for column in ("actualizado_en", "estado", "version", "periodo"):
        op.drop_column("registro_inventario", column)
    op.drop_column("inventario_actual", "periodo")
