"""Queue logic: positions and lookups shared by the routers."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import EntryStatus, QueueEntry, utcnow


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


# Allowed status changes. done / skipped are final.
ALLOWED_TRANSITIONS: dict[EntryStatus, set[EntryStatus]] = {
    EntryStatus.WAITING: {EntryStatus.PRESENTING, EntryStatus.SKIPPED},
    EntryStatus.PRESENTING: {EntryStatus.DONE, EntryStatus.SKIPPED},
    EntryStatus.DONE: set(),
    EntryStatus.SKIPPED: set(),
}


class TransitionError(Exception):
    """Raised when a status change is not allowed."""


def _first_with_status(db: Session, session_id: int, status: EntryStatus) -> QueueEntry | None:
    return db.scalar(
        select(QueueEntry)
        .where(QueueEntry.session_id == session_id, QueueEntry.status == status)
        .order_by(QueueEntry.id)
        .limit(1)
    )


def current_presenting(db: Session, session_id: int) -> QueueEntry | None:
    return _first_with_status(db, session_id, EntryStatus.PRESENTING)


def first_waiting(db: Session, session_id: int) -> QueueEntry | None:
    return _first_with_status(db, session_id, EntryStatus.WAITING)


def change_status(db: Session, entry: QueueEntry, new_status: EntryStatus) -> None:
    """Apply one transition and set timestamps. Does not commit."""
    if new_status not in ALLOWED_TRANSITIONS[entry.status]:
        raise TransitionError(f"Cannot change status from {entry.status.value} to {new_status.value}")
    if new_status == EntryStatus.PRESENTING and current_presenting(db, entry.session_id) is not None:
        raise TransitionError("Another student is already presenting")
    if new_status == EntryStatus.PRESENTING:
        entry.started_at = utcnow()
    else:
        entry.finished_at = utcnow()
    entry.status = new_status
    db.flush()


def call_next(db: Session, session_id: int) -> tuple[QueueEntry | None, QueueEntry | None]:
    """Finish the current student (if any) and call the first waiting one (if any).

    Returns (finished, now_presenting). Does not commit.
    """
    finished = current_presenting(db, session_id)
    if finished is not None:
        change_status(db, finished, EntryStatus.DONE)
    nxt = first_waiting(db, session_id)
    if nxt is not None:
        change_status(db, nxt, EntryStatus.PRESENTING)
    if finished is None and nxt is None:
        raise TransitionError("Queue is empty")
    return finished, nxt


DEFAULT_DURATION_MINUTES = 5.0


def average_duration_minutes(db: Session, session_id: int) -> float:
    """Average defense duration of finished (done) students in this session, default 5 minutes."""
    finished = db.scalars(
        select(QueueEntry).where(
            QueueEntry.session_id == session_id,
            QueueEntry.status == EntryStatus.DONE,
            QueueEntry.started_at.is_not(None),
            QueueEntry.finished_at.is_not(None),
        )
    ).all()
    durations = [(e.finished_at - e.started_at).total_seconds() / 60 for e in finished]
    if not durations:
        return DEFAULT_DURATION_MINUTES
    return sum(durations) / len(durations)


def estimated_wait_minutes(people_ahead_count: int, average_minutes: float) -> int:
    """People ahead x average duration, rounded to whole minutes."""
    return round(people_ahead_count * average_minutes)
