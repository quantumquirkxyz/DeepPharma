"""Persist dataset limitations for state/provenance contract fixtures."""

import sqlalchemy as sa
from alembic import op

revision = "011_dataset_limitations"
down_revision = "010_append_only_postgres"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "conjuntos_datos",
        sa.Column("limitaciones", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("conjuntos_datos", "limitaciones")
