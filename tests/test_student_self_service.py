import pytest

SESSION = {"course": "SQAT", "lab_name": "Lab 3", "date": "2026-12-15"}


@pytest.fixture
def session(client):
    return client.post("/sessions", json=SESSION).json()


@pytest.fixture
def teacher(session):
    return {"X-Teacher-Token": session["teacher_token"]}


def join(client, session_id, name):
    return client.post(
        f"/sessions/{session_id}/entries", json={"student_name": name, "student_id": name}
    ).json()


def leave(client, entry):
    return client.delete(f"/entries/{entry['id']}", headers={"X-Student-Token": entry["student_token"]})


# ---------- join returns a student token ----------


def test_join_returns_student_token(client, session):
    entry = join(client, session["id"], "A")
    assert len(entry["student_token"]) >= 20


def test_student_token_is_not_shown_in_queue_or_position(client, session):
    entry = join(client, session["id"], "A")
    listed = client.get(f"/sessions/{session['id']}/entries").json()[0]
    own = client.get(f"/entries/{entry['id']}").json()
    for body in (listed, own):
        assert "student_token" not in body
        assert "student_token_hash" not in body


# ---------- GET /entries/{id} ----------


def test_check_own_position(client, session):
    join(client, session["id"], "A")
    join(client, session["id"], "B")
    c = join(client, session["id"], "C")
    response = client.get(f"/entries/{c['id']}")
    assert response.status_code == 200
    body = response.json()
    assert body["student_name"] == "C"
    assert body["status"] == "waiting"
    assert body["position"] == 3
    assert body["people_ahead"] == 2


def test_position_updates_after_next(client, session, teacher):
    join(client, session["id"], "A")
    b = join(client, session["id"], "B")
    client.post(f"/sessions/{session['id']}/next", headers=teacher)
    body = client.get(f"/entries/{b['id']}").json()
    assert body["position"] == 1
    assert body["people_ahead"] == 0


def test_presenting_student_has_no_position(client, session, teacher):
    a = join(client, session["id"], "A")
    client.post(f"/sessions/{session['id']}/next", headers=teacher)
    body = client.get(f"/entries/{a['id']}").json()
    assert body["status"] == "presenting"
    assert body["position"] is None
    assert body["people_ahead"] is None


def test_unknown_entry_returns_404(client):
    assert client.get("/entries/999").status_code == 404


# ---------- DELETE /entries/{id} ----------


def test_leave_queue(client, session):
    a = join(client, session["id"], "A")
    response = leave(client, a)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/entries/{a['id']}").status_code == 404
    assert client.get(f"/sessions/{session['id']}/entries").json() == []


def test_leaving_shifts_positions_of_others(client, session):
    a = join(client, session["id"], "A")
    b = join(client, session["id"], "B")
    c = join(client, session["id"], "C")
    leave(client, a)
    assert client.get(f"/entries/{b['id']}").json()["position"] == 1
    assert client.get(f"/entries/{c['id']}").json()["position"] == 2


def test_student_can_rejoin_after_leaving(client, session):
    a = join(client, session["id"], "A")
    leave(client, a)
    response = client.post(
        f"/sessions/{session['id']}/entries", json={"student_name": "A", "student_id": "A"}
    )
    assert response.status_code == 201
    assert response.json()["position"] == 1


def test_leave_without_token_returns_403(client, session):
    a = join(client, session["id"], "A")
    assert client.delete(f"/entries/{a['id']}").status_code == 403
    assert client.get(f"/entries/{a['id']}").status_code == 200


def test_cannot_remove_another_student(client, session):
    a = join(client, session["id"], "A")
    b = join(client, session["id"], "B")
    response = client.delete(f"/entries/{b['id']}", headers={"X-Student-Token": a["student_token"]})
    assert response.status_code == 403
    assert client.get(f"/entries/{b['id']}").status_code == 200


def test_teacher_token_cannot_be_used_to_leave(client, session):
    a = join(client, session["id"], "A")
    response = client.delete(f"/entries/{a['id']}", headers={"X-Student-Token": session["teacher_token"]})
    assert response.status_code == 403


@pytest.mark.parametrize("path", [["presenting"], ["presenting", "done"], ["skipped"]])
def test_only_waiting_student_can_leave(client, session, teacher, path):
    a = join(client, session["id"], "A")
    for new_status in path:
        client.patch(f"/entries/{a['id']}", json={"status": new_status}, headers=teacher)
    response = leave(client, a)
    assert response.status_code == 409
    assert client.get(f"/entries/{a['id']}").status_code == 200


def test_leave_twice_returns_404(client, session):
    a = join(client, session["id"], "A")
    leave(client, a)
    assert leave(client, a).status_code == 404


def test_leave_unknown_entry_returns_404(client):
    assert client.delete("/entries/999", headers={"X-Student-Token": "x"}).status_code == 404


def test_can_leave_closed_session(client, session, teacher):
    a = join(client, session["id"], "A")
    client.post(f"/sessions/{session['id']}/close", headers=teacher)
    assert leave(client, a).status_code == 204


def test_entry_without_token_cannot_be_deleted(client, session, db_session):
    """Entries created directly in the DB (no token) are protected too."""
    from app.models import QueueEntry

    entry = QueueEntry(session_id=session["id"], student_name="X", student_id="X")
    db_session.add(entry)
    db_session.commit()
    response = client.delete(f"/entries/{entry.id}", headers={"X-Student-Token": "anything"})
    assert response.status_code == 403
