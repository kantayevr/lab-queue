"""End-to-end test of the core user flow from docs/MVP.md (the live demo scenario).

1. Instructor creates a session -> session_id + teacher_token
2. Students join -> entry_id + position
3. Anyone opens the queue -> ordered list with statuses
4. Instructor calls next -> first waiting student becomes presenting
5. Instructor marks the student done (or skipped) -> positions update
6. Instructor closes the session -> new joins are rejected
"""


def test_core_flow_end_to_end(client):
    # 1. Instructor creates a session
    r = client.post("/sessions", json={"course": "Capstone", "lab_name": "Lab 1", "date": "2026-12-15"})
    assert r.status_code == 201
    session = r.json()
    sid = session["id"]
    teacher = {"X-Teacher-Token": session["teacher_token"]}

    # 2. Three students join and get positions 1..3
    students = {}
    for i, name in enumerate(["Ali", "Dana", "Timur"], start=1):
        r = client.post(f"/sessions/{sid}/entries", json={"student_name": name, "student_id": f"24100{i}"})
        assert r.status_code == 201
        assert r.json()["position"] == i
        students[name] = r.json()

    # 3. Anyone sees the ordered queue
    queue = client.get(f"/sessions/{sid}/entries").json()
    assert [(e["student_name"], e["status"], e["position"]) for e in queue] == [
        ("Ali", "waiting", 1),
        ("Dana", "waiting", 2),
        ("Timur", "waiting", 3),
    ]

    # 4. Instructor calls next -> Ali presents, Dana becomes 1st, Timur 2nd
    r = client.post(f"/sessions/{sid}/next", headers=teacher)
    assert r.status_code == 200
    assert r.json()["presenting"]["student_name"] == "Ali"
    assert client.get(f"/entries/{students['Timur']['id']}").json()["position"] == 2

    # 5a. Instructor marks Ali done manually
    r = client.patch(f"/entries/{students['Ali']['id']}", json={"status": "done"}, headers=teacher)
    assert r.status_code == 200
    assert r.json()["status"] == "done"

    # 5b. Next -> Dana presents; Timur leaves on his own; next again -> Dana done, queue empty
    client.post(f"/sessions/{sid}/next", headers=teacher)
    timur = students["Timur"]
    r = client.delete(f"/entries/{timur['id']}", headers={"X-Student-Token": timur["student_token"]})
    assert r.status_code == 204
    r = client.post(f"/sessions/{sid}/next", headers=teacher)
    assert r.json()["finished"]["student_name"] == "Dana"
    assert r.json()["presenting"] is None

    queue = client.get(f"/sessions/{sid}/entries").json()
    assert [(e["student_name"], e["status"]) for e in queue] == [("Ali", "done"), ("Dana", "done")]

    # 6. Instructor closes the session -> new joins are rejected
    r = client.post(f"/sessions/{sid}/close", headers=teacher)
    assert r.status_code == 200
    assert r.json()["is_open"] is False
    r = client.post(f"/sessions/{sid}/entries", json={"student_name": "Late", "student_id": "241099"})
    assert r.status_code == 409
