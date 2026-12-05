"""Migrate alert management to RevisionAlerta and add runtime audit tables.

Revision ID: 007_runtime_pending
Revises: 006_datasets
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "007_runtime_pending"
down_revision: str | None = "006_datasets"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())
    if "gestion_alerta" in tables and "revision_alerta" not in tables:
        op.rename_table("gestion_alerta", "revision_alerta")
        with op.batch_alter_table("revision_alerta") as batch:
            batch.alter_column("comentario", new_column_name="observacion")
            batch.alter_column("gestionada_en", new_column_name="fecha")
    elif "revision_alerta" not in tables:
        op.create_table(
            "revision_alerta",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("alerta_id", sa.Integer(), nullable=False),
            sa.Column("estado_anterior", sa.String(30), nullable=False),
            sa.Column("estado_nuevo", sa.String(30), nullable=False),
            sa.Column("actor", sa.String(120), nullable=False),
            sa.Column("observacion", sa.String(500), nullable=True),
            sa.Column(
                "fecha", sa.DateTime(timezone=True), server_default=sa.func.now()
            ),
            sa.ForeignKeyConstraint(["alerta_id"], ["alertas_desabastecimiento.id"]),
        )
    revision_columns = {
        c["name"] for c in sa.inspect(bind).get_columns("revision_alerta")
    }
    with op.batch_alter_table("revision_alerta") as batch:
        if "trace_id" not in revision_columns:
            batch.add_column(sa.Column("trace_id", sa.String(100), nullable=True))
        if "correlation_id" not in revision_columns:
            batch.add_column(sa.Column("correlation_id", sa.String(100), nullable=True))

    if "usuarios_centros" not in tables:
        op.create_table(
            "usuarios_centros",
            sa.Column("usuario_id", sa.Integer(), nullable=False),
            sa.Column("centro_salud_id", sa.Integer(), nullable=False),
            sa.PrimaryKeyConstraint("usuario_id", "centro_salud_id"),
            sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"]),
            sa.ForeignKeyConstraint(["centro_salud_id"], ["centros_salud.id"]),
        )
    for table, columns in {
        "registro_inventario": [("trace_id", sa.String(100))],
        "predicciones_riesgo": [
            ("dias_cobertura", sa.Float()),
            ("origen", sa.String(40), "BASELINE_DETERMINISTA"),
            ("trace_id", sa.String(100)),
        ],
    }.items():
        existing = {c["name"] for c in sa.inspect(bind).get_columns(table)}
        with op.batch_alter_table(table) as batch:
            for item in columns:
                name, column_type, *default = item
                if name not in existing:
                    batch.add_column(
                        sa.Column(
                            name,
                            column_type,
                            nullable=True,
                            server_default=default[0] if default else None,
                        )
                    )
    if "notificaciones_simuladas" not in tables:
        op.create_table(
            "notificaciones_simuladas",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("alerta_id", sa.Integer(), nullable=False),
            sa.Column("destinatario", sa.String(200), nullable=False),
            sa.Column("evento", sa.String(80), nullable=False),
            sa.Column("intento", sa.Integer(), nullable=False),
            sa.Column("resultado", sa.String(30), nullable=False),
            sa.Column("error", sa.String(500), nullable=True),
            sa.Column("idempotency_key", sa.String(160), nullable=False, unique=True),
            sa.Column("trace_id", sa.String(100), nullable=False),
            sa.Column("correlation_id", sa.String(100), nullable=True),
            sa.Column(
                "creado_en", sa.DateTime(timezone=True), server_default=sa.func.now()
            ),
            sa.ForeignKeyConstraint(["alerta_id"], ["alertas_desabastecimiento.id"]),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())
    if "notificaciones_simuladas" in tables:
        op.drop_table("notificaciones_simuladas")
    if "usuarios_centros" in tables:
        op.drop_table("usuarios_centros")
    for table, names in {
        "predicciones_riesgo": ("trace_id", "origen", "dias_cobertura"),
        "registro_inventario": ("trace_id",),
        "revision_alerta": ("correlation_id", "trace_id"),
    }.items():
        if table not in tables:
            continue
        columns = {column["name"] for column in sa.inspect(bind).get_columns(table)}
        for name in names:
            if name in columns:
                op.drop_column(table, name)
                columns.remove(name)
    if "revision_alerta" in tables and "gestion_alerta" not in tables:
        columns = {
            column["name"] for column in sa.inspect(bind).get_columns("revision_alerta")
        }
        if {"observacion", "fecha"}.issubset(columns):
            with op.batch_alter_table("revision_alerta") as batch:
                batch.alter_column("observacion", new_column_name="comentario")
                batch.alter_column("fecha", new_column_name="gestionada_en")
            op.rename_table("revision_alerta", "gestion_alerta")
