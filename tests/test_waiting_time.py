from datetime import datetime, timedelta, timezone

import pytest

from app.models import EntryStatus, QueueEntry
from app.queue import DEFAULT_DURATION_MINUTES, average_duration_minutes, estimated_wait_minutes

SESSION = {"course": "Capstone", "lab_name": "Lab 1", "date": "2026-12-15"}
T0 = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def session(client):
    return client.post("/sessions", json=SESSION).json()


def join(client, session_id, name):
    return client.post(
        f"/sessions/{session_id}/entries", json={"student_name": name, "student_id": name}
    ).json()


def add_finished(db, session_id, name, minutes, status=EntryStatus.DONE):
    """Insert a student who already presented for `minutes` minutes."""
    entry = QueueEntry(
        session_id=session_id,
        student_name=name,
        student_id=name,
        status=status,
        started_at=T0,
        finished_at=T0 + timedelta(minutes=minutes),
    )
    db.add(entry)
    db.commit()


# ---------- unit: formula ----------


@pytest.mark.parametrize(
    ("ahead", "average", "expected"),
    [(0, 5.0, 0), (1, 5.0, 5), (3, 5.0, 15), (2, 7.5, 15), (3, 4.4, 13), (1, 0.4, 0)],
)
def test_estimated_wait_formula(ahead, average, expected):
    assert estimated_wait_minutes(ahead, average) == expected


def test_default_average_when_nobody_finished(db_session, session):
    assert average_duration_minutes(db_session, session["id"]) == DEFAULT_DURATION_MINUTES == 5.0


def test_average_of_finished_students(db_session, session):
    add_finished(db_session, session["id"], "A", 4)
    add_finished(db_session, session["id"], "B", 8)
    assert average_duration_minutes(db_session, session["id"]) == 6.0


def test_skipped_students_do_not_count(db_session, session):
    add_finished(db_session, session["id"], "A", 10)
    add_finished(db_session, session["id"], "B", 1, status=EntryStatus.SKIPPED)
    assert average_duration_minutes(db_session, session["id"]) == 10.0


def test_other_sessions_do_not_count(client, db_session, session):
    other = client.post("/sessions", json=SESSION).json()
    add_finished(db_session, other["id"], "A", 20)
    assert average_duration_minutes(db_session, session["id"]) == 5.0


# ---------- API ----------


def test_first_in_line_waits_zero(client, session):
    assert join(client, session["id"], "A")["estimated_wait_minutes"] == 0


def test_default_5_minutes_per_person_ahead(client, session):
    join(client, session["id"], "A")
    join(client, session["id"], "B")
    c = join(client, session["id"], "C")
    assert c["estimated_wait_minutes"] == 10
    assert client.get(f"/entries/{c['id']}").json()["estimated_wait_minutes"] == 10


def test_uses_real_average_after_defenses(client, db_session, session):
    add_finished(db_session, session["id"], "Done1", 6)
    add_finished(db_session, session["id"], "Done2", 10)  # average 8
    join(client, session["id"], "A")
    b = join(client, session["id"], "B")
    assert b["estimated_wait_minutes"] == 8


def test_queue_view_contains_estimates(client, session):
    for name in "ABC":
        join(client, session["id"], name)
    body = client.get(f"/sessions/{session['id']}/entries").json()
    assert [e["estimated_wait_minutes"] for e in body] == [0, 5, 10]


def test_not_waiting_student_has_no_estimate(client, session):
    a = join(client, session["id"], "A")
    client.post(f"/sessions/{session['id']}/next", headers={"X-Teacher-Token": session["teacher_token"]})
    assert client.get(f"/entries/{a['id']}").json()["estimated_wait_minutes"] is None
