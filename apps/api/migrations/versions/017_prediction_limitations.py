"""Persist explicit limitations for deterministic risk predictions."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "017_prediction_limitations"
down_revision: str | None = "016_inventory_read_audit"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "predicciones_riesgo",
        sa.Column("limitaciones", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("predicciones_riesgo", "limitaciones")
