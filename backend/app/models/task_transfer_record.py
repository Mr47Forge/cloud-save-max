from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TaskTransferRecord(Base):
    __tablename__ = "task_transfer_records"
    __table_args__ = (
        UniqueConstraint(
            "task_uid",
            "savepath",
            "target_name",
            name="uq_task_transfer_records_task_savepath_target",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_uid: Mapped[str] = mapped_column(
        String(64), ForeignKey("tasks.task_uid", ondelete="CASCADE"), nullable=False, index=True
    )
    savepath: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    target_name: Mapped[str] = mapped_column(String(512), nullable=False)
    origin_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    season: Mapped[int | None] = mapped_column(Integer, nullable=True)
    episode: Mapped[int | None] = mapped_column(Integer, nullable=True)
    shareurl: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
