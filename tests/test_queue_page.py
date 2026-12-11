import pytest

SESSION = {"course": "Capstone", "lab_name": "Lab 1", "date": "2026-12-15"}


@pytest.fixture
def session(client):
    return client.post("/sessions", json=SESSION).json()


def join(client, session_id, name):
    return client.post(
        f"/sessions/{session_id}/entries", json={"student_name": name, "student_id": name}
    ).json()


def page(client, session_id):
    return client.get(f"/s/{session_id}")


def test_page_is_html_with_session_info(client, session):
    r = page(client, session["id"])
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/html")
    assert "Capstone · Lab 1" in r.text
    assert "2026-12-15" in r.text
    assert "Open" in r.text


def test_page_auto_refreshes_every_10_seconds(client, session):
    assert '<meta http-equiv="refresh" content="10">' in page(client, session["id"]).text


def test_empty_queue_message(client, session):
    assert "The queue is empty." in page(client, session["id"]).text


def test_page_lists_students_in_order_with_estimates(client, session):
    for name in ["Ali", "Dana", "Timur"]:
        join(client, session["id"], name)
    text = page(client, session["id"]).text
    assert text.index("Ali") < text.index("Dana") < text.index("Timur")
    assert "~0 min" in text and "~5 min" in text and "~10 min" in text
    assert '<strong id="waiting-count">3</strong>' in text


def test_page_shows_who_is_presenting(client, session):
    join(client, session["id"], "Ali")
    join(client, session["id"], "Dana")
    client.post(f"/sessions/{session['id']}/next", headers={"X-Teacher-Token": session["teacher_token"]})
    text = page(client, session["id"]).text
    assert 'id="now-presenting"' in text
    assert "<strong>Ali</strong>" in text
    assert '<strong id="waiting-count">1</strong>' in text


def test_closed_session_is_marked(client, session):
    client.post(f"/sessions/{session['id']}/close", headers={"X-Teacher-Token": session["teacher_token"]})
    assert "Closed — no new joins" in page(client, session["id"]).text


def test_page_does_not_expose_tokens_or_student_ids(client, session):
    entry = client.post(
        f"/sessions/{session['id']}/entries", json={"student_name": "Ali", "student_id": "241001"}
    ).json()
    text = page(client, session["id"]).text
    assert session["teacher_token"] not in text
    assert entry["student_token"] not in text
    assert "241001" not in text


def test_student_name_is_html_escaped(client, session):
    join(client, session["id"], "<script>alert(1)</script>")
    text = page(client, session["id"]).text
    assert "<script>alert(1)</script>" not in text
    assert "&lt;script&gt;" in text


def test_unknown_session_returns_404_page(client):
    r = page(client, 999)
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("text/html")
    assert "Session not found" in r.text
