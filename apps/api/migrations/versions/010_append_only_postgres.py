"""Database-enforced append-only audit chains and idempotency identity.

PostgreSQL is the target enforcement engine. SQLite deliberately remains ORM-hook
protected; its migration only adds durable identity columns and backfills hashes.
The chain is global per audit table, ordered by id. PostgreSQL serializes inserts
with a transaction advisory lock before selecting the predecessor.

Revision ID: 010_append_only_postgres
Revises: 009_inventory_immutability_concurrency
"""

import hashlib
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "010_append_only_postgres"
down_revision: str | None = "009_inventory_immutability_concurrency"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _digest(values: tuple[object, ...]) -> str:
    payload = "|".join(str(value) if value is not None else "" for value in values)
    return hashlib.sha256(payload.encode()).hexdigest()


def _add_columns(bind) -> None:
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("conjuntos_datos")}
    additions = {
        "idempotency_fingerprint": sa.String(64),
        "idempotency_user_id": sa.Integer(),
        "idempotency_scope": sa.String(500),
        "idempotency_operation": sa.String(80),
        "error_details": sa.JSON(),
    }
    missing = [name for name in additions if name not in columns]
    if missing:
        with op.batch_alter_table("conjuntos_datos") as batch:
            for name in missing:
                batch.add_column(sa.Column(name, additions[name], nullable=True))


def _backfill_inventory(bind) -> None:
    rows = list(
        bind.execute(
            sa.text(
                "SELECT id, registrado_en, inventario_id, stock_anterior, stock_nuevo, fuente, actor, trace_id, "
                "previous_hash FROM registro_inventario ORDER BY id"
            )
        )
    )
    previous = None
    for row in rows:
        digest = _digest(
            (
                row.id,
                row.registrado_en.isoformat()
                if row.registrado_en is not None
                else None,
                row.inventario_id,
                row.stock_anterior,
                row.stock_nuevo,
                row.fuente,
                row.actor,
                row.trace_id,
                previous,
            )
        )
        bind.execute(
            sa.text(
                "UPDATE registro_inventario SET previous_hash=:previous_hash, integrity_hash=:integrity_hash WHERE id=:id"
            ),
            {"id": row.id, "previous_hash": previous, "integrity_hash": digest},
        )
        previous = digest


def _backfill_revisions(bind) -> None:
    rows = list(
        bind.execute(
            sa.text(
                "SELECT id, fecha, alerta_id, estado_anterior, estado_nuevo, actor, observacion, trace_id, "
                "correlation_id FROM revision_alerta ORDER BY id"
            )
        )
    )
    previous = None
    for row in rows:
        digest = _digest(
            (
                row.id,
                row.fecha.isoformat() if row.fecha is not None else None,
                row.alerta_id,
                row.estado_anterior,
                row.estado_nuevo,
                row.actor,
                row.observacion,
                row.trace_id,
                row.correlation_id,
                previous,
            )
        )
        bind.execute(
            sa.text(
                "UPDATE revision_alerta SET previous_hash=:previous_hash, integrity_hash=:integrity_hash WHERE id=:id"
            ),
            {"id": row.id, "previous_hash": previous, "integrity_hash": digest},
        )
        previous = digest


def _postgresql_triggers(bind) -> None:
    if bind.dialect.name != "postgresql":
        return
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute(
        "REVOKE UPDATE, DELETE ON registro_inventario, revision_alerta FROM PUBLIC"
    )
    op.execute("""
CREATE OR REPLACE FUNCTION dp_inventory_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'registro_inventario es append-only: UPDATE/DELETE no permitido' USING ERRCODE = '55000';
END $$;
""")
    op.execute("""
CREATE OR REPLACE FUNCTION dp_revision_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'revision_alerta es append-only: UPDATE/DELETE no permitido' USING ERRCODE = '55000';
END $$;
""")
    op.execute("""
CREATE OR REPLACE FUNCTION dp_inventory_chain_insert() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE predecessor text;
BEGIN
  PERFORM pg_advisory_xact_lock(hashtext('deepPharma:registro_inventario'));
  NEW.registrado_en := COALESCE(NEW.registrado_en, clock_timestamp());
  SELECT integrity_hash INTO predecessor FROM registro_inventario ORDER BY id DESC LIMIT 1;
  IF NEW.previous_hash IS DISTINCT FROM predecessor THEN
    RAISE EXCEPTION 'registro_inventario: previous_hash no coincide con la cadena actual' USING ERRCODE = '55000';
  END IF;
  NEW.integrity_hash := encode(digest(concat_ws('|', NEW.id::text, NEW.registrado_en::text, NEW.inventario_id::text, NEW.stock_anterior::text, NEW.stock_nuevo::text, NEW.fuente, NEW.actor, COALESCE(NEW.trace_id, ''), COALESCE(predecessor, '')), 'sha256'), 'hex');
  RETURN NEW;
END $$;
""")
    op.execute("""
CREATE OR REPLACE FUNCTION dp_revision_chain_insert() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE predecessor text;
BEGIN
  PERFORM pg_advisory_xact_lock(hashtext('deepPharma:revision_alerta'));
  NEW.fecha := COALESCE(NEW.fecha, clock_timestamp());
  SELECT integrity_hash INTO predecessor FROM revision_alerta ORDER BY id DESC LIMIT 1;
  IF NEW.previous_hash IS DISTINCT FROM predecessor THEN
    RAISE EXCEPTION 'revision_alerta: previous_hash no coincide con la cadena actual' USING ERRCODE = '55000';
  END IF;
  NEW.integrity_hash := encode(digest(concat_ws('|', NEW.id::text, NEW.fecha::text, NEW.alerta_id::text, NEW.estado_anterior, NEW.estado_nuevo, NEW.actor, COALESCE(NEW.observacion, ''), COALESCE(NEW.trace_id, ''), COALESCE(NEW.correlation_id, ''), COALESCE(predecessor, '')), 'sha256'), 'hex');
  RETURN NEW;
END $$;
""")
    op.execute(
        "DROP TRIGGER IF EXISTS dp_inventory_append_only_guard ON registro_inventario"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS dp_revision_append_only_guard ON revision_alerta"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS dp_inventory_chain_insert ON registro_inventario"
    )
    op.execute("DROP TRIGGER IF EXISTS dp_revision_chain_insert ON revision_alerta")
    op.execute(
        "CREATE TRIGGER dp_inventory_append_only_guard BEFORE UPDATE OR DELETE ON registro_inventario FOR EACH ROW EXECUTE FUNCTION dp_inventory_append_only()"
    )
    op.execute(
        "CREATE TRIGGER dp_revision_append_only_guard BEFORE UPDATE OR DELETE ON revision_alerta FOR EACH ROW EXECUTE FUNCTION dp_revision_append_only()"
    )
    op.execute(
        "CREATE TRIGGER dp_inventory_chain_insert BEFORE INSERT ON registro_inventario FOR EACH ROW EXECUTE FUNCTION dp_inventory_chain_insert()"
    )
    op.execute(
        "CREATE TRIGGER dp_revision_chain_insert BEFORE INSERT ON revision_alerta FOR EACH ROW EXECUTE FUNCTION dp_revision_chain_insert()"
    )


def upgrade() -> None:
    bind = op.get_bind()
    _add_columns(bind)
    _backfill_inventory(bind)
    _backfill_revisions(bind)
    _postgresql_triggers(bind)


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(
            "DROP TRIGGER IF EXISTS dp_inventory_append_only_guard ON registro_inventario"
        )
        op.execute(
            "DROP TRIGGER IF EXISTS dp_revision_append_only_guard ON revision_alerta"
        )
        op.execute(
            "DROP TRIGGER IF EXISTS dp_inventory_chain_insert ON registro_inventario"
        )
        op.execute("DROP TRIGGER IF EXISTS dp_revision_chain_insert ON revision_alerta")
        op.execute("DROP FUNCTION IF EXISTS dp_inventory_append_only()")
        op.execute("DROP FUNCTION IF EXISTS dp_revision_append_only()")
        op.execute("DROP FUNCTION IF EXISTS dp_inventory_chain_insert()")
        op.execute("DROP FUNCTION IF EXISTS dp_revision_chain_insert()")
    columns = {
        column["name"] for column in sa.inspect(bind).get_columns("conjuntos_datos")
    }
    with op.batch_alter_table("conjuntos_datos") as batch:
        for name in (
            "error_details",
            "idempotency_operation",
            "idempotency_scope",
            "idempotency_user_id",
            "idempotency_fingerprint",
        ):
            if name in columns:
                batch.drop_column(name)
