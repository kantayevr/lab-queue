import pytest

from app.security import hash_token, verify_token

PAYLOAD = {"course": "SQAT", "lab_name": "Lab 3", "date": "2026-12-15"}


def create(client):
    response = client.post("/sessions", json=PAYLOAD)
    assert response.status_code == 201
    return response.json()


def test_create_session_returns_token_and_is_open(client):
    data = create(client)
    assert data["id"] > 0
    assert data["course"] == "SQAT"
    assert data["lab_name"] == "Lab 3"
    assert data["date"] == "2026-12-15"
    assert data["is_open"] is True
    assert len(data["teacher_token"]) >= 20


def test_two_sessions_get_different_tokens(client):
    assert create(client)["teacher_token"] != create(client)["teacher_token"]


@pytest.mark.parametrize(
    "payload",
    [
        {"course": "", "lab_name": "Lab 3", "date": "2026-12-15"},
        {"course": "SQAT", "lab_name": "", "date": "2026-12-15"},
        {"course": "SQAT", "lab_name": "Lab 3", "date": "not-a-date"},
        {"course": "SQAT", "lab_name": "Lab 3"},
        {"course": "x" * 101, "lab_name": "Lab 3", "date": "2026-12-15"},
    ],
)
def test_create_session_invalid_payload_returns_422(client, payload):
    assert client.post("/sessions", json=payload).status_code == 422


def test_get_session_does_not_expose_token(client):
    created = create(client)
    response = client.get(f"/sessions/{created['id']}")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert "teacher_token" not in body
    assert "teacher_token_hash" not in body


def test_get_unknown_session_returns_404(client):
    assert client.get("/sessions/999").status_code == 404


def test_close_session_with_valid_token(client):
    created = create(client)
    response = client.post(
        f"/sessions/{created['id']}/close", headers={"X-Teacher-Token": created["teacher_token"]}
    )
    assert response.status_code == 200
    assert response.json()["is_open"] is False
    assert client.get(f"/sessions/{created['id']}").json()["is_open"] is False


def test_close_session_without_token_returns_403(client):
    created = create(client)
    assert client.post(f"/sessions/{created['id']}/close").status_code == 403


def test_close_session_with_wrong_token_returns_403(client):
    created = create(client)
    response = client.post(f"/sessions/{created['id']}/close", headers={"X-Teacher-Token": "wrong"})
    assert response.status_code == 403
    assert client.get(f"/sessions/{created['id']}").json()["is_open"] is True


def test_token_of_other_session_is_rejected(client):
    first, second = create(client), create(client)
    response = client.post(
        f"/sessions/{second['id']}/close", headers={"X-Teacher-Token": first["teacher_token"]}
    )
    assert response.status_code == 403


def test_close_already_closed_session_returns_409(client):
    created = create(client)
    headers = {"X-Teacher-Token": created["teacher_token"]}
    client.post(f"/sessions/{created['id']}/close", headers=headers)
    assert client.post(f"/sessions/{created['id']}/close", headers=headers).status_code == 409


def test_close_unknown_session_returns_404(client):
    assert client.post("/sessions/999/close", headers={"X-Teacher-Token": "x"}).status_code == 404


def test_token_is_stored_hashed():
    token = "secret"
    assert hash_token(token) != token
    assert verify_token(token, hash_token(token))
    assert not verify_token(None, hash_token(token))
    assert not verify_token("other", hash_token(token))
