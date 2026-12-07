"""Persist adapter outcomes on risk predictions."""

import sqlalchemy as sa
from alembic import op

revision = "012_prediction_adapter_outcome"
down_revision = "011_dataset_limitations"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predicciones_riesgo",
        sa.Column(
            "adapter_outcome",
            sa.Enum(
                "SIMULADO_REGISTRADO",
                "SIMULADO_ERROR",
                "TIMEOUT",
                "INCOMPATIBLE",
                "RECUPERADO",
                native_enum=False,
                length=30,
            ),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column("predicciones_riesgo", "adapter_outcome")
