"""Add persisted drift observations with explicit claim boundaries.

Revision ID: 019_drift_observations
Revises: 018_model_registry
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "019_drift_observations"
down_revision: str | None = "018_model_registry"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "drift_observations",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("model_id", sa.String(length=36), nullable=False),
        sa.Column("dataset_id", sa.String(length=120), nullable=False),
        sa.Column("reference_dataset_id", sa.String(length=120), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("input_quality", sa.JSON(), nullable=False),
        sa.Column("feature_distributions", sa.JSON(), nullable=False),
        sa.Column("target_distribution", sa.JSON(), nullable=True),
        sa.Column("performance_metrics", sa.JSON(), nullable=False),
        sa.Column("comparison", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("alert_reference", sa.String(length=64), nullable=True),
        sa.Column(
            "alert_state",
            sa.String(length=20),
            nullable=False,
            server_default="not_required",
        ),
        sa.Column("evidence_scope", sa.String(length=60), nullable=False),
        sa.Column("claim_boundaries", sa.JSON(), nullable=False),
    )
    op.create_index(
        "ix_drift_observations_model_id", "drift_observations", ["model_id"]
    )
    op.create_index(
        "ix_drift_observations_model_time",
        "drift_observations",
        ["model_id", "observed_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_drift_observations_model_time", table_name="drift_observations")
    op.drop_index("ix_drift_observations_model_id", table_name="drift_observations")
    op.drop_table("drift_observations")
