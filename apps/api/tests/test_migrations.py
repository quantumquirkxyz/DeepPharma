import os
import sqlite3
import subprocess
import sys
from pathlib import Path

API_ROOT = Path(__file__).parents[1]
MIGRATIONS = API_ROOT / "migrations" / "versions"


def run_alembic(database: Path, *arguments: str) -> None:
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{database}"}
    subprocess.run(
        [sys.executable, "-m", "alembic", *arguments],
        cwd=API_ROOT,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )


def schema(database: Path) -> tuple[set[str], dict[str, set[str]], dict[str, set[str]]]:
    with sqlite3.connect(database) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        columns = {
            table: {
                row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')
            }
            for table in tables
        }
        indexes = {
            table: {
                row[1] for row in connection.execute(f'PRAGMA index_list("{table}")')
            }
            for table in tables
        }
    return tables, columns, indexes


def assert_revision_006_schema(database: Path) -> None:
    tables, columns, indexes = schema(database)
    assert {"gestion_alerta", "conjuntos_datos"} <= tables
    assert "revision_alerta" not in tables
    assert columns["conjuntos_datos"] == {
        "id",
        "version",
        "fuente",
        "estado",
        "registros",
        "errores",
        "datos",
        "recibido_en",
    }
    assert "ix_medicamentos_nombre" in indexes["medicamentos"]
    assert "ix_centros_salud_nombre" in indexes["centros_salud"]
    assert "ix_usuarios_username" in indexes["usuarios"]


def assert_revision_007_schema(database: Path) -> None:
    tables, columns, indexes = schema(database)
    assert {
        "revision_alerta",
        "usuarios_centros",
        "notificaciones_simuladas",
    } <= tables
    assert "gestion_alerta" not in tables
    assert {
        "id",
        "alerta_id",
        "estado_anterior",
        "estado_nuevo",
        "actor",
        "observacion",
        "fecha",
        "trace_id",
        "correlation_id",
    } <= columns["revision_alerta"]
    assert {"previous_hash", "integrity_hash"}.isdisjoint(columns["revision_alerta"])
    assert {"dias_cobertura", "origen", "trace_id"} <= columns["predicciones_riesgo"]
    assert "trace_id" in columns["registro_inventario"]
    assert "trace_id" not in columns["conjuntos_datos"]
    with sqlite3.connect(database) as connection:
        unique_indexes = {
            row[1]
            for row in connection.execute(
                'PRAGMA index_list("notificaciones_simuladas")'
            )
            if row[2]
        }
        unique_columns = {
            row[2]
            for index in unique_indexes
            for row in connection.execute(f'PRAGMA index_info("{index}")')
        }
        assert "idempotency_key" in unique_columns
    assert "ix_medicamentos_nombre" in indexes["medicamentos"]


def assert_revision_008_schema(database: Path) -> None:
    tables, columns, _indexes = schema(database)
    assert {
        "revision_alerta",
        "conjuntos_datos",
        "registro_inventario",
        "inventario_actual",
    } <= tables
    assert {"previous_hash", "integrity_hash"} <= columns["revision_alerta"]
    assert "trace_id" in columns["conjuntos_datos"]


def assert_head_schema(database: Path) -> None:
    tables, columns, indexes = schema(database)
    assert {
        "revision_alerta",
        "usuarios_centros",
        "notificaciones_simuladas",
        "conjuntos_datos",
        "registered_models",
        "model_registry_events",
        "drift_observations",
        "access_denied_events",
    } <= tables
    assert {"previous_hash", "integrity_hash"} <= columns["revision_alerta"]
    assert {"previous_hash", "integrity_hash"} <= columns["registro_inventario"]
    assert "version" in columns["inventario_actual"]
    assert {
        "idempotency_key",
        "idempotency_fingerprint",
        "idempotency_user_id",
        "idempotency_scope",
        "idempotency_operation",
    } <= columns["inventario_actual"]
    assert {
        "adapter_outcome",
        "idempotency_key",
        "idempotency_fingerprint",
        "idempotency_user_id",
    } <= columns["predicciones_riesgo"]
    assert "idempotency_key" in columns["conjuntos_datos"]
    assert "trace_id" in columns["conjuntos_datos"]
    assert {
        "idempotency_fingerprint",
        "idempotency_user_id",
        "idempotency_scope",
        "idempotency_operation",
        "error_details",
    } <= columns["conjuntos_datos"]
    assert {
        "previous_hash",
        "event_hash",
        "scope",
        "outcome",
        "trace_id",
    } <= columns["model_registry_events"]
    assert {
        "digest",
        "state",
        "kill_switch_enabled",
        "event_chain_head",
        "event_count",
    } <= columns["registered_models"]
    assert {
        "evidence_scope",
        "claim_boundaries",
        "comparison",
        "alert_reference",
        "alert_state",
    } <= columns["drift_observations"]
    assert "ix_medicamentos_nombre" in indexes["medicamentos"]
    assert "ix_centros_salud_nombre" in indexes["centros_salud"]
    assert "ix_usuarios_username" in indexes["usuarios"]


def test_postgresql_enforcement_migration_is_defined_without_claiming_execution() -> (
    None
):
    sql = (MIGRATIONS / "010_append_only_postgres.py").read_text()
    assert "pg_advisory_xact_lock" in sql
    assert "REVOKE UPDATE, DELETE" in sql
    assert "CREATE TRIGGER dp_inventory_append_only_guard" in sql
    assert "CREATE TRIGGER dp_revision_append_only_guard" in sql
    assert "previous_hash no coincide" in sql
    assert 'bind.dialect.name != "postgresql"' in sql


def test_access_denied_migration_declares_append_only_enforcement() -> None:
    sql = (MIGRATIONS / "020_access_denied_events.py").read_text()
    assert 'op.create_table(\n        "access_denied_events"' in sql
    assert "REVOKE UPDATE, DELETE" in sql
    assert "CREATE TRIGGER dp_access_denied_events_append_only_guard" in sql
    assert "append-only" in sql


def test_alembic_upgrade_head_is_idempotent_on_sqlite(tmp_path: Path) -> None:
    database = tmp_path / "migration.db"
    run_alembic(database, "upgrade", "head")
    run_alembic(database, "upgrade", "head")
    assert_head_schema(database)


def test_alembic_downgrade_008_to_007_and_reupgrade_on_sqlite(
    tmp_path: Path,
) -> None:
    database = tmp_path / "migration.db"
    run_alembic(database, "upgrade", "head")
    run_alembic(database, "downgrade", "007_runtime_pending")
    assert_revision_007_schema(database)
    run_alembic(database, "upgrade", "008_adr030_integrity")
    assert_revision_008_schema(database)
    run_alembic(database, "upgrade", "head")
    assert_head_schema(database)


def test_alembic_downgrade_007_then_008_chain_on_sqlite(tmp_path: Path) -> None:
    database = tmp_path / "migration.db"
    run_alembic(database, "upgrade", "head")
    run_alembic(database, "downgrade", "006_datasets")
    assert_revision_006_schema(database)
    run_alembic(database, "upgrade", "007_runtime_pending")
    assert_revision_007_schema(database)
    run_alembic(database, "upgrade", "008_adr030_integrity")
    assert_revision_008_schema(database)
    run_alembic(database, "upgrade", "head")
    assert_head_schema(database)


def test_alembic_full_reupgrade_after_supported_downgrade_on_sqlite(
    tmp_path: Path,
) -> None:
    database = tmp_path / "migration.db"
    run_alembic(database, "upgrade", "head")
    run_alembic(database, "downgrade", "006_datasets")
    assert_revision_006_schema(database)
    run_alembic(database, "upgrade", "head")
    assert_head_schema(database)
