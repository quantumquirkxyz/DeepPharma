"""Persist dataset limitations for state/provenance contract fixtures."""

from alembic import op
import sqlalchemy as sa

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
