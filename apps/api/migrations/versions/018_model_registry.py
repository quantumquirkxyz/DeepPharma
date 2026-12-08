"""Add the auditable model registry and hash-linked lifecycle events.

Revision ID: 018_model_registry
Revises: 017_prediction_limitations
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "018_model_registry"
down_revision: str | None = "017_prediction_limitations"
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
        sa.Column("event_chain_head", sa.String(length=64), nullable=True),
        sa.Column("event_count", sa.Integer(), nullable=False, server_default="0"),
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
        sa.Column("trace_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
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
    _create_postgres_append_only_guard()


def _create_postgres_append_only_guard() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return
    op.execute(
        """
        CREATE OR REPLACE FUNCTION dp_model_registry_events_append_only()
        RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'model_registry_events es append-only';
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        "CREATE TRIGGER dp_model_registry_events_guard "
        "BEFORE UPDATE OR DELETE ON model_registry_events "
        "FOR EACH ROW EXECUTE FUNCTION dp_model_registry_events_append_only()"
    )


def downgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        op.execute(
            "DROP TRIGGER IF EXISTS dp_model_registry_events_guard "
            "ON model_registry_events"
        )
        op.execute("DROP FUNCTION IF EXISTS dp_model_registry_events_append_only()")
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
