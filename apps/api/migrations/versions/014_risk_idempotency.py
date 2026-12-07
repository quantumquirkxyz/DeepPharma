"""Persist risk evaluation idempotency identity."""

import sqlalchemy as sa
from alembic import op

revision = "014_risk_idempotency"
down_revision = "013_contract_idempotency"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predicciones_riesgo",
        sa.Column("idempotency_key", sa.String(length=160), nullable=True),
    )
    op.add_column(
        "predicciones_riesgo",
        sa.Column("idempotency_fingerprint", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "predicciones_riesgo",
        sa.Column("idempotency_user_id", sa.Integer(), nullable=True),
    )
    op.create_index(
        "ix_predicciones_riesgo_idempotency_key",
        "predicciones_riesgo",
        ["idempotency_key"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_predicciones_riesgo_idempotency_key", table_name="predicciones_riesgo"
    )
    op.drop_column("predicciones_riesgo", "idempotency_user_id")
    op.drop_column("predicciones_riesgo", "idempotency_fingerprint")
    op.drop_column("predicciones_riesgo", "idempotency_key")
