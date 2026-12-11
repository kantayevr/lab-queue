"""Queue logic: positions and lookups shared by the routers."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import EntryStatus, QueueEntry


def people_ahead(db: Session, entry: QueueEntry) -> int:
    """Number of waiting students who joined before this entry (queue order = id order)."""
    return db.scalar(
        select(func.count())
        .select_from(QueueEntry)
        .where(
            QueueEntry.session_id == entry.session_id,
            QueueEntry.status == EntryStatus.WAITING,
            QueueEntry.id < entry.id,
        )
    )


def position_of(db: Session, entry: QueueEntry) -> int | None:
    """1-based position among waiting students, None if the entry is not waiting."""
    if entry.status != EntryStatus.WAITING:
        return None
    return people_ahead(db, entry) + 1


def find_entry(db: Session, session_id: int, student_id: str) -> QueueEntry | None:
    return db.scalar(
        select(QueueEntry).where(QueueEntry.session_id == session_id, QueueEntry.student_id == student_id)
    )


def list_entries(db: Session, session_id: int) -> list[QueueEntry]:
    """All entries of a session in queue order (join order)."""
    return list(
        db.scalars(select(QueueEntry).where(QueueEntry.session_id == session_id).order_by(QueueEntry.id))
    )
