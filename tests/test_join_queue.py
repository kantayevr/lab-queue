import pytest
from sqlalchemy.exc import IntegrityError

from app.models import EntryStatus, QueueEntry

SESSION = {"course": "SQAT", "lab_name": "Lab 3", "date": "2026-12-15"}


@pytest.fixture
def session(client):
    return client.post("/sessions", json=SESSION).json()


def join(client, session_id, name="Ali", student_id="241001"):
    return client.post(
        f"/sessions/{session_id}/entries", json={"student_name": name, "student_id": student_id}
    )


def test_first_student_gets_position_1(client, session):
    response = join(client, session["id"])
    assert response.status_code == 201
    body = response.json()
    assert body["session_id"] == session["id"]
    assert body["student_name"] == "Ali"
    assert body["student_id"] == "241001"
    assert body["status"] == "waiting"
    assert body["position"] == 1
    assert body["people_ahead"] == 0


def test_positions_increase_in_join_order(client, session):
    positions = [join(client, session["id"], f"S{i}", str(i)).json()["position"] for i in range(1, 4)]
    assert positions == [1, 2, 3]


def test_position_counts_only_waiting_students(client, session, db_session):
    first = join(client, session["id"], "A", "1").json()
    entry = db_session.get(QueueEntry, first["id"])
    entry.status = EntryStatus.DONE
    db_session.commit()
    assert join(client, session["id"], "B", "2").json()["position"] == 1


def test_queues_of_different_sessions_are_independent(client, session):
    other = client.post("/sessions", json=SESSION).json()
    join(client, session["id"], "A", "1")
    assert join(client, other["id"], "B", "2").json()["position"] == 1


def test_same_student_id_in_another_session_is_allowed(client, session):
    other = client.post("/sessions", json=SESSION).json()
    assert join(client, session["id"]).status_code == 201
    assert join(client, other["id"]).status_code == 201


def test_duplicate_student_returns_409(client, session):
    join(client, session["id"])
    response = join(client, session["id"], name="Another name")
    assert response.status_code == 409
    assert "already" in response.json()["detail"]


def test_join_closed_session_returns_409(client, session):
    client.post(f"/sessions/{session['id']}/close", headers={"X-Teacher-Token": session["teacher_token"]})
    response = join(client, session["id"])
    assert response.status_code == 409
    assert response.json()["detail"] == "Session is closed"


def test_join_unknown_session_returns_404(client):
    assert join(client, 999).status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"student_name": "", "student_id": "1"},
        {"student_name": "   ", "student_id": "1"},
        {"student_name": "Ali", "student_id": ""},
        {"student_name": "Ali"},
        {"student_id": "1"},
        {"student_name": "x" * 101, "student_id": "1"},
    ],
)
def test_invalid_payload_returns_422(client, session, payload):
    assert client.post(f"/sessions/{session['id']}/entries", json=payload).status_code == 422


def test_whitespace_is_trimmed(client, session):
    body = join(client, session["id"], name="  Ali  ", student_id=" 241001 ").json()
    assert body["student_name"] == "Ali"
    assert body["student_id"] == "241001"


def test_race_condition_duplicate_returns_409(client, session, monkeypatch):
    """If the pre-check misses a parallel insert, the DB constraint still yields 409."""
    join(client, session["id"])
    monkeypatch.setattr("app.routers.entries.find_entry", lambda *args: None)
    assert join(client, session["id"]).status_code == 409


def test_db_constraint_exists(db_session, client, session):
    db_session.add(QueueEntry(session_id=session["id"], student_name="A", student_id="7"))
    db_session.commit()
    db_session.add(QueueEntry(session_id=session["id"], student_name="B", student_id="7"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
