import pytest

from app.models import EntryStatus, QueueEntry

SESSION = {"course": "SQAT", "lab_name": "Lab 3", "date": "2026-12-15"}


@pytest.fixture
def session(client):
    return client.post("/sessions", json=SESSION).json()


@pytest.fixture
def headers(session):
    return {"X-Teacher-Token": session["teacher_token"]}


def join(client, session_id, name):
    return client.post(
        f"/sessions/{session_id}/entries", json={"student_name": name, "student_id": name}
    ).json()


def call_next(client, session, headers):
    return client.post(f"/sessions/{session['id']}/next", headers=headers)


def patch(client, entry_id, new_status, headers):
    return client.patch(f"/entries/{entry_id}", json={"status": new_status}, headers=headers)


def statuses(client, session):
    body = client.get(f"/sessions/{session['id']}/entries").json()
    return {e["student_name"]: e["status"] for e in body}


# ---------- POST /sessions/{id}/next ----------


def test_first_next_calls_first_student(client, session, headers):
    join(client, session["id"], "A")
    join(client, session["id"], "B")
    response = call_next(client, session, headers)
    assert response.status_code == 200
    body = response.json()
    assert body["finished"] is None
    assert body["presenting"]["student_name"] == "A"
    assert body["presenting"]["status"] == "presenting"
    assert statuses(client, session) == {"A": "presenting", "B": "waiting"}


def test_next_finishes_current_and_calls_following(client, session, headers):
    for name in "ABC":
        join(client, session["id"], name)
    call_next(client, session, headers)
    body = call_next(client, session, headers).json()
    assert body["finished"]["student_name"] == "A"
    assert body["finished"]["status"] == "done"
    assert body["presenting"]["student_name"] == "B"
    assert statuses(client, session) == {"A": "done", "B": "presenting", "C": "waiting"}


def test_positions_shift_after_next(client, session, headers):
    for name in "ABC":
        join(client, session["id"], name)
    call_next(client, session, headers)
    body = client.get(f"/sessions/{session['id']}/entries").json()
    assert [e["position"] for e in body] == [None, 1, 2]


def test_last_next_finishes_without_new_presenter(client, session, headers):
    join(client, session["id"], "A")
    call_next(client, session, headers)
    body = call_next(client, session, headers).json()
    assert body["finished"]["student_name"] == "A"
    assert body["presenting"] is None


def test_next_on_empty_queue_returns_409(client, session, headers):
    response = call_next(client, session, headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "Queue is empty"


def test_next_after_everyone_finished_returns_409(client, session, headers):
    join(client, session["id"], "A")
    call_next(client, session, headers)
    call_next(client, session, headers)
    assert call_next(client, session, headers).status_code == 409


def test_next_works_on_closed_session(client, session, headers):
    """Closing stops new joins, but the teacher still processes the queue."""
    join(client, session["id"], "A")
    client.post(f"/sessions/{session['id']}/close", headers=headers)
    assert call_next(client, session, headers).status_code == 200


def test_next_sets_timestamps(client, session, headers, db_session):
    a = join(client, session["id"], "A")
    join(client, session["id"], "B")
    call_next(client, session, headers)
    call_next(client, session, headers)
    entry = db_session.get(QueueEntry, a["id"])
    db_session.refresh(entry)
    assert entry.started_at is not None
    assert entry.finished_at is not None
    assert entry.finished_at >= entry.started_at


def test_next_without_token_returns_403(client, session):
    join(client, session["id"], "A")
    assert client.post(f"/sessions/{session['id']}/next").status_code == 403
    assert statuses(client, session) == {"A": "waiting"}


def test_next_with_wrong_token_returns_403(client, session):
    join(client, session["id"], "A")
    response = call_next(client, session, {"X-Teacher-Token": "wrong"})
    assert response.status_code == 403


def test_next_unknown_session_returns_404(client, headers):
    assert client.post("/sessions/999/next", headers=headers).status_code == 404


# ---------- PATCH /entries/{id} ----------


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        (["presenting"], "presenting"),
        (["skipped"], "skipped"),
        (["presenting", "done"], "done"),
        (["presenting", "skipped"], "skipped"),
    ],
)
def test_allowed_transitions(client, session, headers, path, expected):
    entry = join(client, session["id"], "A")
    for new_status in path:
        response = patch(client, entry["id"], new_status, headers)
        assert response.status_code == 200
    assert response.json()["status"] == expected


@pytest.mark.parametrize(
    ("path", "forbidden"),
    [
        ([], "done"),  # waiting -> done: must present first
        ([], "waiting"),  # waiting -> waiting
        (["presenting"], "waiting"),  # cannot go back
        (["presenting"], "presenting"),
        (["skipped"], "presenting"),  # final state
        (["presenting", "done"], "skipped"),  # final state
        (["presenting", "done"], "waiting"),
    ],
)
def test_forbidden_transitions_return_409(client, session, headers, path, forbidden):
    entry = join(client, session["id"], "A")
    for new_status in path:
        patch(client, entry["id"], new_status, headers)
    response = patch(client, entry["id"], forbidden, headers)
    assert response.status_code == 409


def test_only_one_student_can_present(client, session, headers):
    a = join(client, session["id"], "A")
    b = join(client, session["id"], "B")
    patch(client, a["id"], "presenting", headers)
    response = patch(client, b["id"], "presenting", headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "Another student is already presenting"


def test_skipped_waiting_student_frees_position(client, session, headers):
    a = join(client, session["id"], "A")
    join(client, session["id"], "B")
    patch(client, a["id"], "skipped", headers)
    body = client.get(f"/sessions/{session['id']}/entries").json()
    assert body[1]["student_name"] == "B"
    assert body[1]["position"] == 1


def test_next_skips_over_skipped_students(client, session, headers):
    a = join(client, session["id"], "A")
    join(client, session["id"], "B")
    patch(client, a["id"], "skipped", headers)
    assert call_next(client, session, headers).json()["presenting"]["student_name"] == "B"


def test_patch_invalid_status_value_returns_422(client, session, headers):
    entry = join(client, session["id"], "A")
    assert patch(client, entry["id"], "finished", headers).status_code == 422


def test_patch_without_token_returns_403(client, session):
    entry = join(client, session["id"], "A")
    response = client.patch(f"/entries/{entry['id']}", json={"status": "skipped"})
    assert response.status_code == 403


def test_patch_with_token_of_other_session_returns_403(client, session):
    other = client.post("/sessions", json=SESSION).json()
    entry = join(client, session["id"], "A")
    response = patch(client, entry["id"], "skipped", {"X-Teacher-Token": other["teacher_token"]})
    assert response.status_code == 403


def test_patch_unknown_entry_returns_404(client, headers):
    assert patch(client, 999, "skipped", headers).status_code == 404


def test_failed_transition_does_not_change_data(client, session, headers, db_session):
    entry = join(client, session["id"], "A")
    patch(client, entry["id"], "done", headers)  # 409
    stored = db_session.get(QueueEntry, entry["id"])
    db_session.refresh(stored)
    assert stored.status == EntryStatus.WAITING
    assert stored.finished_at is None
