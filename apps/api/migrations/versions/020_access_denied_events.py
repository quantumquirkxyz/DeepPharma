"""Persist append-only access-denied events."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "020_access_denied_events"
down_revision: str | None = "019_drift_observations"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "access_denied_events",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("actor", sa.String(length=120), nullable=True),
        sa.Column("path", sa.String(length=500), nullable=False),
        sa.Column("method", sa.String(length=16), nullable=False),
        sa.Column("reason", sa.String(length=120), nullable=False),
        sa.Column("trace_id", sa.String(length=100), nullable=True),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("REVOKE UPDATE, DELETE ON access_denied_events FROM PUBLIC")
        op.execute(
            """
CREATE OR REPLACE FUNCTION dp_access_denied_events_append_only()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION
    'access_denied_events es append-only: UPDATE/DELETE no permitido'
    USING ERRCODE = '55000';
END $$;
"""
        )
        op.execute(
            """
CREATE TRIGGER dp_access_denied_events_append_only_guard
BEFORE UPDATE OR DELETE ON access_denied_events FOR EACH ROW
EXECUTE FUNCTION dp_access_denied_events_append_only()
"""
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(
            "DROP TRIGGER IF EXISTS dp_access_denied_events_append_only_guard "
            "ON access_denied_events"
        )
        op.execute("DROP FUNCTION IF EXISTS dp_access_denied_events_append_only()")
    op.drop_table("access_denied_events")
