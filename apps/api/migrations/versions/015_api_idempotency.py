"""Persist idempotency claims for every retryable API mutation."""

import sqlalchemy as sa
from alembic import op

revision = "015_api_idempotency"
down_revision = "014_risk_idempotency"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "api_idempotency",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(length=160), nullable=False),
        sa.Column("fingerprint", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("operation", sa.String(length=80), nullable=False),
        sa.Column("resource_ids", sa.JSON(), nullable=False),
        sa.Column(
            "creado_en", sa.DateTime(timezone=True), server_default=sa.func.now()
        ),
        sa.UniqueConstraint("key", name="uq_api_idempotency_key"),
    )


def downgrade() -> None:
    op.drop_table("api_idempotency")
