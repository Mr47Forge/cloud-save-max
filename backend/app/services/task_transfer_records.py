from __future__ import annotations

from typing import Any, Iterable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.task_transfer_record import TaskTransferRecord


def normalize_record_savepath(savepath: str | None) -> str:
    raw = str(savepath or "").strip()
    if not raw:
        return "/"
    if raw in {"0", "/"}:
        return "/"
    if not raw.startswith("/"):
        raw = "/" + raw
    raw = raw.rstrip("/")
    return raw or "/"


def normalize_record_name(name: str | None) -> str:
    return str(name or "").strip().lower()


def load_recorded_target_names(db: Session, *, task_uid: str, savepath: str | None) -> set[str]:
    uid = str(task_uid or "").strip()
    if not uid:
        return set()
    sp = normalize_record_savepath(savepath)
    rows = db.execute(
        select(TaskTransferRecord.target_name).where(
            TaskTransferRecord.task_uid == uid,
            TaskTransferRecord.savepath == sp,
        )
    ).scalars().all()
    return {normalize_record_name(name) for name in rows if str(name or "").strip()}


def get_latest_recorded_episode(db: Session, *, task_uid: str, savepath: str | None) -> int:
    uid = str(task_uid or "").strip()
    if not uid:
        return 0
    sp = normalize_record_savepath(savepath)
    value = db.execute(
        select(func.max(TaskTransferRecord.episode)).where(
            TaskTransferRecord.task_uid == uid,
            TaskTransferRecord.savepath == sp,
            TaskTransferRecord.episode.is_not(None),
        )
    ).scalar()
    try:
        return int(value or 0)
    except Exception:
        return 0


def record_transferred_files(
    db: Session,
    *,
    task_uid: str,
    savepath: str | None,
    items: Iterable[dict[str, Any]],
    shareurl: str | None = None,
) -> int:
    uid = str(task_uid or "").strip()
    if not uid:
        return 0
    sp = normalize_record_savepath(savepath)
    existing = load_recorded_target_names(db, task_uid=uid, savepath=sp)
    created = 0
    for item in items:
        target_name = str((item or {}).get("target_name") or "").strip()
        if not target_name:
            continue
        key = normalize_record_name(target_name)
        if key in existing:
            continue
        season = item.get("season")
        episode = item.get("episode")
        row = TaskTransferRecord(
            task_uid=uid,
            savepath=sp,
            target_name=target_name,
            origin_name=(str(item.get("origin_name") or "").strip() or None),
            season=(int(season) if season not in (None, "") else None),
            episode=(int(episode) if episode not in (None, "") else None),
            shareurl=(str(shareurl or "").strip()[:1024] or None),
        )
        db.add(row)
        existing.add(key)
        created += 1
    if created:
        db.flush()
    return created


def clear_task_transfer_records(db: Session, *, task_uid: str, savepath: str | None = None) -> int:
    uid = str(task_uid or "").strip()
    if not uid:
        return 0
    query = db.query(TaskTransferRecord).filter(TaskTransferRecord.task_uid == uid)
    if savepath is not None:
        query = query.filter(TaskTransferRecord.savepath == normalize_record_savepath(savepath))
    return int(query.delete(synchronize_session=False) or 0)


def count_task_transfer_records(db: Session, *, task_uid: str) -> int:
    uid = str(task_uid or "").strip()
    if not uid:
        return 0
    value = db.execute(
        select(func.count(TaskTransferRecord.id)).where(TaskTransferRecord.task_uid == uid)
    ).scalar()
    return int(value or 0)
