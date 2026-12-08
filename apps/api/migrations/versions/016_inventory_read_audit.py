"""Persist scoped inventory read audit evidence."""

import hashlib

import sqlalchemy as sa
from alembic import op

revision = "016_inventory_read_audit"
down_revision = "015_api_idempotency"
branch_labels = None
depends_on = None


def _inventory_hash(row, previous_hash: str | None) -> str:
    values = (
        row.id,
        row.registrado_en.isoformat() if row.registrado_en is not None else None,
        row.inventario_id,
        row.stock_anterior,
        row.stock_nuevo,
        row.fuente,
        row.actor,
        row.trace_id,
        row.periodo,
        row.version,
        row.estado,
        row.actualizado_en.isoformat() if row.actualizado_en is not None else None,
        previous_hash,
    )
    return hashlib.sha256(
        "|".join(str(value) if value is not None else "" for value in values).encode()
    ).hexdigest()


def _refresh_inventory_hashes(bind) -> None:
    rows = list(
        bind.execute(
            sa.text(
                "SELECT id, registrado_en, inventario_id, stock_anterior, "
                "stock_nuevo, fuente, actor, trace_id, periodo, version, estado, "
                "actualizado_en FROM registro_inventario ORDER BY id"
            )
        )
    )
    previous_hash = None
    for row in rows:
        integrity_hash = _inventory_hash(row, previous_hash)
        bind.execute(
            sa.text(
                "UPDATE registro_inventario SET previous_hash=:previous_hash, "
                "integrity_hash=:integrity_hash WHERE id=:id"
            ),
            {
                "id": row.id,
                "previous_hash": previous_hash,
                "integrity_hash": integrity_hash,
            },
        )
        previous_hash = integrity_hash


def _refresh_legacy_inventory_hashes(bind) -> None:
    rows = list(
        bind.execute(
            sa.text(
                "SELECT id, registrado_en, inventario_id, stock_anterior, "
                "stock_nuevo, fuente, actor, trace_id FROM registro_inventario "
                "ORDER BY id"
            )
        )
    )
    previous_hash = None
    for row in rows:
        values = (
            row.id,
            row.registrado_en.isoformat() if row.registrado_en is not None else None,
            row.inventario_id,
            row.stock_anterior,
            row.stock_nuevo,
            row.fuente,
            row.actor,
            row.trace_id,
            previous_hash,
        )
        integrity_hash = hashlib.sha256(
            "|".join(
                str(value) if value is not None else "" for value in values
            ).encode()
        ).hexdigest()
        bind.execute(
            sa.text(
                "UPDATE registro_inventario SET previous_hash=:previous_hash, "
                "integrity_hash=:integrity_hash WHERE id=:id"
            ),
            {
                "id": row.id,
                "previous_hash": previous_hash,
                "integrity_hash": integrity_hash,
            },
        )
        previous_hash = integrity_hash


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
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(
            "DROP TRIGGER IF EXISTS dp_inventory_append_only_guard "
            "ON registro_inventario"
        )
        op.execute(
            """
CREATE OR REPLACE FUNCTION dp_inventory_chain_insert() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE predecessor text;
BEGIN
  PERFORM pg_advisory_xact_lock(hashtext('deepPharma:registro_inventario'));
  NEW.registrado_en := COALESCE(NEW.registrado_en, clock_timestamp());
  SELECT integrity_hash INTO predecessor
    FROM registro_inventario ORDER BY id DESC LIMIT 1;
  IF NEW.previous_hash IS DISTINCT FROM predecessor THEN
    RAISE EXCEPTION
      'registro_inventario: previous_hash no coincide con la cadena actual'
      USING ERRCODE = '55000';
  END IF;
  NEW.integrity_hash := encode(
    digest(
      concat_ws(
        '|', NEW.id::text, NEW.registrado_en::text, NEW.inventario_id::text,
        NEW.stock_anterior::text, NEW.stock_nuevo::text, NEW.fuente,
        NEW.actor, COALESCE(NEW.trace_id, ''), COALESCE(NEW.periodo, ''),
        COALESCE(NEW.version::text, ''), COALESCE(NEW.estado, ''),
        COALESCE(NEW.actualizado_en::text, ''), COALESCE(predecessor, '')
      ),
      'sha256'
    ),
    'hex'
  );
  RETURN NEW;
END $$;
"""
        )
    _refresh_inventory_hashes(bind)
    if bind.dialect.name == "postgresql":
        op.execute(
            """
CREATE TRIGGER dp_inventory_append_only_guard
BEFORE UPDATE OR DELETE ON registro_inventario FOR EACH ROW
EXECUTE FUNCTION dp_inventory_append_only()
"""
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
            "DROP TRIGGER IF EXISTS dp_inventory_append_only_guard "
            "ON registro_inventario"
        )
        op.execute(
            "DROP TRIGGER IF EXISTS dp_inventory_read_audit_append_only_guard "
            "ON auditoria_lectura_inventario"
        )
        op.execute("DROP FUNCTION IF EXISTS dp_inventory_read_audit_append_only()")
        op.execute(
            """
CREATE OR REPLACE FUNCTION dp_inventory_chain_insert() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE predecessor text;
BEGIN
  PERFORM pg_advisory_xact_lock(hashtext('deepPharma:registro_inventario'));
  NEW.registrado_en := COALESCE(NEW.registrado_en, clock_timestamp());
  SELECT integrity_hash INTO predecessor
    FROM registro_inventario ORDER BY id DESC LIMIT 1;
  IF NEW.previous_hash IS DISTINCT FROM predecessor THEN
    RAISE EXCEPTION
      'registro_inventario: previous_hash no coincide con la cadena actual'
      USING ERRCODE = '55000';
  END IF;
  NEW.integrity_hash := encode(
    digest(
      concat_ws(
        '|', NEW.id::text, NEW.registrado_en::text, NEW.inventario_id::text,
        NEW.stock_anterior::text, NEW.stock_nuevo::text, NEW.fuente,
        NEW.actor, COALESCE(NEW.trace_id, ''), COALESCE(predecessor, '')
      ),
      'sha256'
    ),
    'hex'
  );
  RETURN NEW;
END $$;
"""
        )
        _refresh_legacy_inventory_hashes(bind)
        op.execute(
            """
CREATE TRIGGER dp_inventory_append_only_guard
BEFORE UPDATE OR DELETE ON registro_inventario FOR EACH ROW
EXECUTE FUNCTION dp_inventory_append_only()
"""
        )
    else:
        _refresh_legacy_inventory_hashes(bind)
    op.drop_table("auditoria_lectura_inventario")
    for column in ("actualizado_en", "estado", "version", "periodo"):
        op.drop_column("registro_inventario", column)
    op.drop_column("inventario_actual", "periodo")
