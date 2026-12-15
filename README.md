# LabQueue — queue for lab defenses and assignment submissions

Instructor opens a queue session, students join it from a phone or laptop and see their position and status (`waiting` → `presenting` → `done` / `skipped`) instead of crowding at the classroom door.

**Author:** Ramazan Kantayev, Dauren Nagumash SE-2418 · **Course:** Capstone Project · **Track:** B — Engineering Governance & Zero-Defect
**Stack:** Python 3.10+, FastAPI, SQLAlchemy 2, SQLite, Pydantic 2, pytest, ruff, GitHub Actions

![CI](https://github.com/kantayevr/lab-queue/actions/workflows/ci.yml/badge.svg)

## Documentation

| Document | Content |
|---|---|
| [Project Charter](docs/CHARTER.md) | Problem, stakeholders, objectives, scope, success criteria |
| [Agreed MVP](docs/MVP.md) | MoSCoW priorities, Definition of Done, deferred features |
| [Prior-Work Snapshot](docs/PRIOR_WORK.md) | Baseline commit `d22fbec`, tag `v0.0-baseline`, initial risks |
| [Repository & Task Board Setup](docs/WORKSPACE.md) | Branching rules, PR rules, board columns |
| [Individual Responsibilities](docs/RESPONSIBILITIES.md) | RACI matrix, continuity plan |
| [Backlog](docs/BACKLOG.md) | Issues with acceptance criteria, API plan |
| Task board | https://github.com/users/kantayevr/projects/1 |

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/kantayevr/lab-queue.git
cd lab-queue
python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\activate
# macOS / Linux:         source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Interactive API docs (Swagger UI): http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
- Live queue page for students: http://127.0.0.1:8000/s/1 (replace `1` with the session id)

The SQLite database file `labqueue.db` is created automatically. To use another database set the `DATABASE_URL` environment variable. If the data model changed after an update, delete `labqueue.db` and restart.

## Run tests and lint

```bash
ruff check .
pytest --cov=app --cov-report=term-missing
```

CI (GitHub Actions) runs the same commands on every pull request and fails if coverage of `app/` drops below 80%.

## API

Teacher actions need the `X-Teacher-Token` header (returned once when the session is created).
Leaving the queue needs the `X-Student-Token` header (returned once when the student joins).
Tokens are stored only as SHA-256 hashes.

| Method | Path | Who | Description | Errors |
|---|---|---|---|---|
| POST | `/sessions` | Teacher | Create a session, returns `teacher_token` | 422 |
| GET | `/sessions/{id}` | Anyone | Session info | 404 |
| POST | `/sessions/{id}/close` | Teacher | Close session (no new joins) | 403, 404, 409 |
| POST | `/sessions/{id}/entries` | Student | Join queue, returns position and `student_token` | 404, 409, 422 |
| GET | `/sessions/{id}/entries` | Anyone | Whole queue with positions | 404 |
| POST | `/sessions/{id}/next` | Teacher | Current → `done`, first waiting → `presenting` | 403, 404, 409 |
| PATCH | `/entries/{id}` | Teacher | Change status of one entry | 403, 404, 409, 422 |
| GET | `/entries/{id}` | Student | Own status, position, people ahead | 404 |
| DELETE | `/entries/{id}` | Student | Leave the queue (only while waiting) | 403, 404, 409 |
| GET | `/s/{id}` | Anyone (browser) | HTML page of the live queue, auto-refresh every 10 s | 404 |
| GET | `/health` | Anyone | Service health | — |

### Entry status model

```
waiting ──► presenting ──► done
   │             │
   └──► skipped ◄┘
```

`done` and `skipped` are final. Only one student can be `presenting` at a time. A student who leaves (`DELETE`) is removed and may join again.

### Estimated waiting time

Every waiting entry has `estimated_wait_minutes` = people ahead × average defense duration of students already `done` in this session (5 minutes by default until someone finishes), rounded to whole minutes.

### Examples (curl)

```bash
# 1. Teacher creates a session
curl -X POST http://127.0.0.1:8000/sessions \
  -H "Content-Type: application/json" \
  -d '{"course": "Capstone", "lab_name": "Lab 1", "date": "2026-12-15"}'
# -> {"id": 1, ..., "is_open": true, "teacher_token": "<TEACHER_TOKEN>"}

# 2. Student joins
curl -X POST http://127.0.0.1:8000/sessions/1/entries \
  -H "Content-Type: application/json" \
  -d '{"student_name": "Ali", "student_id": "241001"}'
# -> {"id": 1, "status": "waiting", "position": 1, "people_ahead": 0, "student_token": "<STUDENT_TOKEN>", ...}

# 3. Anyone views the queue
curl http://127.0.0.1:8000/sessions/1/entries

# 4. Teacher calls the next student
curl -X POST http://127.0.0.1:8000/sessions/1/next -H "X-Teacher-Token: <TEACHER_TOKEN>"

# 5. Teacher marks the student done
curl -X PATCH http://127.0.0.1:8000/entries/1 \
  -H "X-Teacher-Token: <TEACHER_TOKEN>" -H "Content-Type: application/json" \
  -d '{"status": "done"}'

# 6. Student checks own position / leaves the queue
curl http://127.0.0.1:8000/entries/2
curl -X DELETE http://127.0.0.1:8000/entries/2 -H "X-Student-Token: <STUDENT_TOKEN>"

# 7. Teacher closes the session
curl -X POST http://127.0.0.1:8000/sessions/1/close -H "X-Teacher-Token: <TEACHER_TOKEN>"
```

On Windows PowerShell use `curl.exe` instead of `curl`, or run the same requests from Swagger UI.

## Demo scenario (5 minutes, Swagger UI + queue page)

1. `POST /sessions` → copy `id` and `teacher_token`.
2. `POST /sessions/{id}/entries` three times (Ali, Dana, Timur) → positions 1, 2, 3.
3. Join Ali again → **409** (duplicate protection).
4. `GET /sessions/{id}/entries` → ordered queue.
5. `POST /sessions/{id}/next` without token → **403**; with token → Ali is `presenting`, Dana is 1st.
6. `PATCH /entries/{Ali}` with `{"status": "waiting"}` → **409** (forbidden transition).
7. `DELETE /entries/{Timur}` with Timur's `student_token` → **204**, queue shrinks.
8. Open `/s/{id}` in a browser (or on a phone) → live queue with "Now presenting" and estimated waiting time.
9. `POST /sessions/{id}/close` → try to join → **409**; the page shows "Closed".

The same scenario is automated in [`tests/test_e2e_core_flow.py`](tests/test_e2e_core_flow.py).

## Project structure

```
app/
  main.py            FastAPI app, routers, /health
  database.py        engine, session, get_db
  models.py          QueueSession, QueueEntry, EntryStatus
  schemas.py         request / response models
  queue.py           positions, status transitions, call next, waiting time
  security.py        token generation and hashing
  routers/
    sessions.py      create / get / close session
    entries.py       join, view queue, next, status change, position, leave
    pages.py         HTML queue page /s/{id}
  templates/
    queue.html       Jinja2 template of the queue page
tests/               pytest suite (unit, API, end-to-end)
docs/                charter, MVP, prior work, workspace, RACI, backlog
.github/             CI workflow, PR and issue templates
```

## Contribution rules

No direct pushes to `main`. Work in `type/<issue>-<name>` branches → pull request with `Closes #N` → green CI (ruff + pytest + coverage ≥ 80%) → squash merge. Details: [WORKSPACE.md](docs/WORKSPACE.md).

## Out of scope (v2)

QR code to join a session, Telegram / e-mail notifications, LMS / SSO integration, mobile apps, analytics — see [MVP.md](docs/MVP.md).
