"""Durable promotion workflow runs.

Revision ID: 011_promotion_runs
Revises: 010_append_only_postgres
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "011_promotion_runs"
down_revision: str | None = "010_append_only_postgres"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "promotion_runs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("model_version", sa.String(length=120), nullable=False),
        sa.Column("dataset_version", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("origin", sa.String(length=40), nullable=False),
        sa.Column("trace_id", sa.String(length=100), nullable=False),
        sa.Column("actor", sa.String(length=120), nullable=False),
        sa.Column("reason", sa.String(length=500), nullable=True),
        sa.Column("input_data", sa.JSON(), nullable=False),
        sa.Column("result", sa.JSON(), nullable=True),
        sa.Column("history", sa.JSON(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()
        ),
    )
    op.create_index(
        "ix_promotion_runs_model_version", "promotion_runs", ["model_version"]
    )
    op.create_index("ix_promotion_runs_status", "promotion_runs", ["status"])
    op.create_index("ix_promotion_runs_trace_id", "promotion_runs", ["trace_id"])


def downgrade() -> None:
    op.drop_index("ix_promotion_runs_trace_id", table_name="promotion_runs")
    op.drop_index("ix_promotion_runs_status", table_name="promotion_runs")
    op.drop_index("ix_promotion_runs_model_version", table_name="promotion_runs")
    op.drop_table("promotion_runs")
