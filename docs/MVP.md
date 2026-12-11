# Agreed MVP — LabQueue v1

Prioritization method: **MoSCoW**. The MVP = all *Must Have* items. *Should Have* items are delivered only if all Must Have items are Done. *Won't Have (v1)* items are deferred to v2.

## Core user flow (must work end-to-end at the demo)

1. Instructor creates a session → receives `session_id` and `teacher_token`.
2. Students join the session → each receives `entry_id` and position.
3. Anyone opens the queue → sees ordered list with statuses.
4. Instructor calls next → first `waiting` student becomes `presenting`.
5. Instructor marks the student `done` (or `skipped`) → positions of the others update.
6. Instructor closes the session → new joins are rejected.

## MVP items

| ID | Feature / MVP Element | Priority | Definition of Done |
|---|---|---|---|
| MVP-1 | Session management: create session (course, lab, date), get session, close session; teacher actions protected by `X-Teacher-Token` header | Must Have | `POST /sessions`, `GET /sessions/{id}`, `POST /sessions/{id}/close` work; wrong/missing token → 403; tests pass |
| MVP-2 | Join queue: student name + student ID; duplicate student in the same session rejected; joining a closed session rejected | Must Have | `POST /sessions/{id}/entries` returns entry with position and a one-time `student_token`; duplicate → 409; closed → 409; tests pass |
| MVP-3 | View queue: ordered list of entries with position and status | Must Have | `GET /sessions/{id}/entries` returns entries ordered by join time; positions are 1..N for `waiting` entries |
| MVP-4 | Instructor flow: call next, mark `done` / `skipped` | Must Have | `POST /sessions/{id}/next` moves current `presenting` → `done` and first `waiting` → `presenting`; `PATCH /entries/{id}` changes status; invalid transitions → 409 |
| MVP-5 | Student self-service: check own position, leave queue | Must Have | `GET /entries/{id}` returns position and people ahead; `DELETE /entries/{id}` removes a `waiting` entry and requires the `X-Student-Token` returned on join (a student cannot remove another student) |
| MVP-6 | Persistence & quality gate: SQLite via SQLAlchemy, pytest suite, CI (ruff + pytest) on every PR | Must Have | Data survives restart; CI green; coverage of `app/` ≥ 80% |
| MVP-7 | Repository documentation (README, CHARTER, MVP, PRIOR_WORK, WORKSPACE, RESPONSIBILITIES, BACKLOG) | Must Have | Files present, up to date and linked to board issues |
| MVP-8 | Estimated waiting time = people ahead × average duration of finished defenses (default 5 min) | Should Have | `GET /entries/{id}` includes `estimated_wait_minutes`; unit-tested |
| MVP-9 | Minimal web page (Jinja2) showing live queue with auto-refresh every 10 s | Should Have | `GET /s/{id}` renders the queue in a browser |
| MVP-10 | Telegram / e-mail notifications ("you are next") | Won't Have (v1) | Deferred to v2 |
| MVP-11 | LMS / schedule integration, university SSO login | Won't Have (v1) | Deferred to v2 |
| MVP-12 | Mobile apps, priority queues, analytics dashboard | Won't Have (v1) | Deferred to v2 |

## Rationale for deferring out-of-scope features

- **Notifications (Telegram / e-mail):** require an external bot / SMTP setup, secrets management and extra failure modes. The core problem — knowing your position — is already solved by the queue page. Adding them now would put the Must Have deadline at risk for a solo developer.
- **LMS integration & SSO:** depend on university systems and permissions outside the developer's control; they cannot be guaranteed within the iteration. A simple student-ID field is enough for v1.
- **Mobile apps:** the web page and API already work on phones; native apps would double the work without solving a new problem.
- **Priority queues & analytics:** nice to have, but not part of the minimal flow; they increase the number of states and tests (Track B requires zero defects, so scope is kept small).

**Risk of including v2 features in v1:** scope creep, unfinished Must Have items, lower test coverage and more defects — directly hurting SC-3, SC-4 and SC-5.
