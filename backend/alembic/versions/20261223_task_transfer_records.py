"""task transfer records

Revision ID: 20261223_task_transfer_records
Revises: 20260706_drop_enddate_update_subdir
Create Date: 2026-12-23 00:00:00.000000

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "20261223_task_transfer_records"
down_revision = "20260706_drop_enddate_update_subdir"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if "task_transfer_records" in inspector.get_table_names():
        return
    op.create_table(
        "task_transfer_records",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("task_uid", sa.String(length=64), nullable=False),
        sa.Column("savepath", sa.String(length=255), nullable=False),
        sa.Column("target_name", sa.String(length=512), nullable=False),
        sa.Column("origin_name", sa.String(length=512), nullable=True),
        sa.Column("season", sa.Integer(), nullable=True),
        sa.Column("episode", sa.Integer(), nullable=True),
        sa.Column("shareurl", sa.String(length=1024), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["task_uid"], ["tasks.task_uid"], ondelete="CASCADE"),
        sa.UniqueConstraint(
            "task_uid",
            "savepath",
            "target_name",
            name="uq_task_transfer_records_task_savepath_target",
        ),
    )
    op.create_index("ix_task_transfer_records_task_uid", "task_transfer_records", ["task_uid"])
    op.create_index("ix_task_transfer_records_savepath", "task_transfer_records", ["savepath"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if "task_transfer_records" not in inspector.get_table_names():
        return
    op.drop_index("ix_task_transfer_records_savepath", table_name="task_transfer_records")
    op.drop_index("ix_task_transfer_records_task_uid", table_name="task_transfer_records")
    op.drop_table("task_transfer_records")
