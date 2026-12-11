import enum
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EntryStatus(str, enum.Enum):
    WAITING = "waiting"
    PRESENTING = "presenting"
    DONE = "done"
    SKIPPED = "skipped"


class QueueSession(Base):
    """A lab defense / submission session opened by the instructor."""

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    course: Mapped[str] = mapped_column(String(100))
    lab_name: Mapped[str] = mapped_column(String(100))
    date: Mapped[date] = mapped_column(Date)
    teacher_token_hash: Mapped[str] = mapped_column(String(64))
    is_open: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    entries: Mapped[list["QueueEntry"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="QueueEntry.joined_at",
    )


class QueueEntry(Base):
    """A student's place in a session queue."""

    __tablename__ = "queue_entries"
    __table_args__ = (UniqueConstraint("session_id", "student_id", name="uq_session_student"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("sessions.id"))
    student_name: Mapped[str] = mapped_column(String(100))
    student_id: Mapped[str] = mapped_column(String(50))
    student_token_hash: Mapped[str | None] = mapped_column(String(64), default=None)
    status: Mapped[EntryStatus] = mapped_column(
        Enum(EntryStatus, values_callable=lambda e: [m.value for m in e]),
        default=EntryStatus.WAITING,
    )
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    session: Mapped[QueueSession] = relationship(back_populates="entries")
