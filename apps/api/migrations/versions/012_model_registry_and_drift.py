"""Add the auditable model registry and drift observations.

Revision ID: 012_model_registry_and_drift
Revises: 011_promotion_runs
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "012_model_registry_and_drift"
down_revision: str | None = "011_promotion_runs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "registered_models",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("version", sa.String(length=120), nullable=False),
        sa.Column("digest", sa.String(length=64), nullable=False),
        sa.Column("state", sa.String(length=20), nullable=False),
        sa.Column("owner", sa.String(length=120), nullable=False),
        sa.Column("model_card", sa.JSON(), nullable=False),
        sa.Column("baseline", sa.JSON(), nullable=False),
        sa.Column("kill_switch_enabled", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("name", "version", name="uq_registered_model_name_version"),
    )
    op.create_index("ix_registered_models_name", "registered_models", ["name"])
    op.create_index("ix_registered_models_state", "registered_models", ["state"])
    op.create_table(
        "model_registry_events",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("model_id", sa.String(length=36), nullable=False),
        sa.Column("action", sa.String(length=40), nullable=False),
        sa.Column("actor", sa.String(length=120), nullable=False),
        sa.Column("reason", sa.String(length=500), nullable=False),
        sa.Column("scope", sa.JSON(), nullable=False),
        sa.Column("outcome", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.String(length=40), nullable=False),
        sa.Column("previous_hash", sa.String(length=64), nullable=True),
        sa.Column("event_hash", sa.String(length=64), nullable=False),
    )
    op.create_index(
        "ix_model_registry_events_model_id", "model_registry_events", ["model_id"]
    )
    op.create_index(
        "ix_model_registry_events_model_time",
        "model_registry_events",
        ["model_id", "created_at"],
    )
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
    op.drop_index(
        "ix_model_registry_events_model_time", table_name="model_registry_events"
    )
    op.drop_index(
        "ix_model_registry_events_model_id", table_name="model_registry_events"
    )
    op.drop_table("model_registry_events")
    op.drop_index("ix_registered_models_state", table_name="registered_models")
    op.drop_index("ix_registered_models_name", table_name="registered_models")
    op.drop_table("registered_models")
