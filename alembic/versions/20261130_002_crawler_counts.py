"""add crawler submission counters

Revision ID: 20261130_002
Revises: 20261130_001
Create Date: 2026-11-30
"""

from alembic import op
import sqlalchemy as sa


revision = "20261130_002"
down_revision = "20261130_001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "crawler_instances",
        sa.Column("duplicate_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "crawler_instances",
        sa.Column("invalid_url_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.alter_column("crawler_instances", "duplicate_count", server_default=None)
    op.alter_column("crawler_instances", "invalid_url_count", server_default=None)


def downgrade() -> None:
    op.drop_column("crawler_instances", "invalid_url_count")
    op.drop_column("crawler_instances", "duplicate_count")
