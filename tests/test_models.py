from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import EntryStatus, QueueEntry, QueueSession


def make_session(db) -> QueueSession:
    s = QueueSession(course="SQAT", lab_name="Lab 1", date=date(2026, 12, 15), teacher_token_hash="x" * 64)
    db.add(s)
    db.commit()
    return s


def test_session_defaults(db_session):
    s = make_session(db_session)
    assert s.id is not None
    assert s.is_open is True
    assert s.created_at is not None


def test_entry_defaults_to_waiting(db_session):
    s = make_session(db_session)
    e = QueueEntry(session_id=s.id, student_name="Ali", student_id="241001")
    db_session.add(e)
    db_session.commit()
    assert e.status == EntryStatus.WAITING
    assert e.started_at is None
    assert e.finished_at is None


def test_entries_ordered_by_join_time(db_session):
    s = make_session(db_session)
    for i, name in enumerate(["A", "B", "C"]):
        db_session.add(QueueEntry(session_id=s.id, student_name=name, student_id=str(i)))
        db_session.commit()
    db_session.refresh(s)
    assert [e.student_name for e in s.entries] == ["A", "B", "C"]


def test_same_student_cannot_join_twice(db_session):
    s = make_session(db_session)
    db_session.add(QueueEntry(session_id=s.id, student_name="Ali", student_id="241001"))
    db_session.commit()
    db_session.add(QueueEntry(session_id=s.id, student_name="Ali", student_id="241001"))
    with pytest.raises(IntegrityError):
        db_session.commit()
