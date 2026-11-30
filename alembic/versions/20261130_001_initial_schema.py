"""initial schema

Revision ID: 20261130_001
Revises:
Create Date: 2026-11-30
"""

from alembic import op
import sqlalchemy as sa


revision = "20261130_001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "batches",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("batch_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("duplicate_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("invalid_url_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_urls", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("processing_started_at", sa.DateTime(timezone=True)),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
        sa.Column("export_path", sa.Text()),
        sa.CheckConstraint("total_urls >= 0", name="ck_batches_total_urls"),
        sa.UniqueConstraint("batch_number", name="uq_batches_batch_number"),
    )

    op.create_table(
        "crawler_instances",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("crawler_name", sa.String(length=100), nullable=False),
        sa.Column("member_identifier", sa.String(length=100), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.UniqueConstraint("crawler_name", name="uq_crawler_instances_crawler_name"),
    )
    op.create_index(
        "ix_crawler_instances_member_identifier",
        "crawler_instances",
        ["member_identifier"],
    )

    op.create_table(
        "collected_urls",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("original_url", sa.Text(), nullable=False),
        sa.Column("normalized_url", sa.Text(), nullable=False),
        sa.Column("domain", sa.String(length=253), nullable=False),
        sa.Column("source_url", sa.Text()),
        sa.Column("crawler_id", sa.String(length=100), nullable=False),
        sa.Column("discovered_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("category_hint", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("batch_id", sa.BigInteger()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("length(normalized_url) > 0", name="ck_collected_urls_normalized_url"),
        sa.ForeignKeyConstraint(["batch_id"], ["batches.id"], ondelete="SET NULL"),
        sa.UniqueConstraint("normalized_url", name="uq_collected_urls_normalized_url"),
    )
    op.create_index("ix_collected_urls_status_batch", "collected_urls", ["status", "batch_id"])
    op.create_index("ix_collected_urls_domain", "collected_urls", ["domain"])
    op.create_index("ix_collected_urls_crawler_id", "collected_urls", ["crawler_id"])
    op.create_index("ix_collected_urls_batch_id", "collected_urls", ["batch_id"])

    op.create_table(
        "verification_records",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("collected_url_id", sa.BigInteger(), nullable=False),
        sa.Column("verification_status", sa.String(length=50), nullable=False),
        sa.Column("category", sa.String(length=100)),
        sa.Column("evidence_summary", sa.Text()),
        sa.Column("reviewer", sa.String(length=100)),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("notes", sa.Text()),
        sa.ForeignKeyConstraint(["collected_url_id"], ["collected_urls.id"], ondelete="CASCADE"),
    )
    op.create_index(
        "ix_verification_records_collected_url_id",
        "verification_records",
        ["collected_url_id"],
    )

    op.create_table(
        "submissions",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("collected_url_id", sa.BigInteger(), nullable=False),
        sa.Column("submission_status", sa.String(length=50), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True)),
        sa.Column("result", sa.Text()),
        sa.Column("notes", sa.Text()),
        sa.ForeignKeyConstraint(["collected_url_id"], ["collected_urls.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_submissions_collected_url_id", "submissions", ["collected_url_id"])


def downgrade() -> None:
    op.drop_table("submissions")
    op.drop_table("verification_records")
    op.drop_table("collected_urls")
    op.drop_table("crawler_instances")
    op.drop_table("batches")
