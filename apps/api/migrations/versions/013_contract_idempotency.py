"""Add idempotency identity to inventory mutations and constrain adapter outcomes."""

import sqlalchemy as sa
from alembic import op

revision = "013_contract_idempotency"
down_revision = "012_prediction_adapter_outcome"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "inventario_actual",
        sa.Column("idempotency_key", sa.String(length=160), nullable=True),
    )
    op.add_column(
        "inventario_actual",
        sa.Column("idempotency_fingerprint", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "inventario_actual",
        sa.Column("idempotency_user_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "inventario_actual",
        sa.Column("idempotency_scope", sa.String(length=500), nullable=True),
    )
    op.add_column(
        "inventario_actual",
        sa.Column("idempotency_operation", sa.String(length=80), nullable=True),
    )
    with op.batch_alter_table("inventario_actual") as batch:
        batch.create_unique_constraint(
            "uq_inventario_idempotency_key", ["idempotency_key"]
        )
    with op.batch_alter_table("predicciones_riesgo") as batch:
        batch.create_check_constraint(
            "ck_prediccion_adapter_outcome",
            "adapter_outcome IS NULL OR adapter_outcome IN "
            "('SIMULADO_REGISTRADO', 'SIMULADO_ERROR', 'TIMEOUT', "
            "'INCOMPATIBLE', 'RECUPERADO')",
        )


def downgrade() -> None:
    with op.batch_alter_table("predicciones_riesgo") as batch:
        batch.drop_constraint("ck_prediccion_adapter_outcome", type_="check")
    with op.batch_alter_table("inventario_actual") as batch:
        batch.drop_constraint("uq_inventario_idempotency_key", type_="unique")
    for name in (
        "idempotency_operation",
        "idempotency_scope",
        "idempotency_user_id",
        "idempotency_fingerprint",
        "idempotency_key",
    ):
        op.drop_column("inventario_actual", name)
