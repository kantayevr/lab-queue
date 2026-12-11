import pytest

from app.models import EntryStatus, QueueEntry

SESSION = {"course": "SQAT", "lab_name": "Lab 3", "date": "2026-12-15"}


@pytest.fixture
def session(client):
    return client.post("/sessions", json=SESSION).json()


def join(client, session_id, name, student_id):
    return client.post(
        f"/sessions/{session_id}/entries", json={"student_name": name, "student_id": student_id}
    ).json()


def set_status(db, entry_id, status):
    entry = db.get(QueueEntry, entry_id)
    entry.status = status
    db.commit()


def test_empty_queue_returns_empty_list(client, session):
    response = client.get(f"/sessions/{session['id']}/entries")
    assert response.status_code == 200
    assert response.json() == []


def test_queue_is_in_join_order_with_positions(client, session):
    for i, name in enumerate(["A", "B", "C"], start=1):
        join(client, session["id"], name, str(i))
    body = client.get(f"/sessions/{session['id']}/entries").json()
    assert [e["student_name"] for e in body] == ["A", "B", "C"]
    assert [e["position"] for e in body] == [1, 2, 3]
    assert [e["people_ahead"] for e in body] == [0, 1, 2]
    assert all(e["status"] == "waiting" for e in body)


def test_only_waiting_entries_are_numbered(client, session, db_session):
    a = join(client, session["id"], "A", "1")
    b = join(client, session["id"], "B", "2")
    join(client, session["id"], "C", "3")
    join(client, session["id"], "D", "4")
    set_status(db_session, a["id"], EntryStatus.DONE)
    set_status(db_session, b["id"], EntryStatus.PRESENTING)

    body = client.get(f"/sessions/{session['id']}/entries").json()
    by_name = {e["student_name"]: e for e in body}
    assert by_name["A"]["status"] == "done" and by_name["A"]["position"] is None
    assert by_name["B"]["status"] == "presenting" and by_name["B"]["position"] is None
    assert by_name["C"]["position"] == 1 and by_name["C"]["people_ahead"] == 0
    assert by_name["D"]["position"] == 2 and by_name["D"]["people_ahead"] == 1


def test_queue_positions_match_single_entry_positions(client, session):
    """List view and join response must agree on positions."""
    joined = [join(client, session["id"], n, n) for n in ["A", "B", "C"]]
    listed = client.get(f"/sessions/{session['id']}/entries").json()
    assert [e["position"] for e in joined] == [e["position"] for e in listed]


def test_queue_shows_only_own_session(client, session):
    other = client.post("/sessions", json=SESSION).json()
    join(client, session["id"], "A", "1")
    join(client, other["id"], "B", "2")
    body = client.get(f"/sessions/{session['id']}/entries").json()
    assert [e["student_name"] for e in body] == ["A"]


def test_closed_session_queue_is_still_visible(client, session):
    join(client, session["id"], "A", "1")
    client.post(f"/sessions/{session['id']}/close", headers={"X-Teacher-Token": session["teacher_token"]})
    body = client.get(f"/sessions/{session['id']}/entries").json()
    assert len(body) == 1


def test_view_unknown_session_returns_404(client):
    assert client.get("/sessions/999/entries").status_code == 404
