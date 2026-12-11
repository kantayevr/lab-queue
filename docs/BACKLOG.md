# Backlog — LabQueue v1

Create each row as a GitHub issue (use the same number order so commits like `(#3)` match). Priority: P1 = Must, P2 = Should, P3 = Won't (v1).

| # | Title | MVP | Priority | CLO | Column | Acceptance criteria |
|---|---|---|---|---|---|---|
| 1 | docs: write Project Charter and Agreed MVP | MVP-7 | P1 | CLO1 | Charter & Setup | CHARTER.md has 5 sections; MVP.md has MoSCoW table with DoD |
| 2 | chore: repository setup, branch protection, CI, templates | MVP-6 | P1 | CLO3 | Charter & Setup | `main` protected; CI runs on PR; PR & issue templates exist; baseline tag `v0.0-baseline` created |
| 3 | docs: Prior-Work Snapshot, RACI, workspace description | MVP-7 | P1 | CLO3 | Charter & Setup | PRIOR_WORK.md contains baseline hash; RESPONSIBILITIES.md and WORKSPACE.md complete |
| 4 | feat: database models and app skeleton | MVP-6 | P1 | CLO3 | To Do | Session and QueueEntry tables created on startup; `GET /health` → 200 |
| 5 | feat: create / get / close session with teacher token | MVP-1 | P1 | CLO3 | To Do | Create returns `teacher_token`; close without token → 403; tests |
| 6 | feat: join queue | MVP-2 | P1 | CLO3 | To Do | Returns entry with position; duplicate student → 409; closed session → 409; tests |
| 7 | feat: view queue with positions | MVP-3 | P1 | CLO3 | To Do | Entries ordered by `joined_at`; waiting entries numbered 1..N; tests |
| 8 | feat: call next and change entry status | MVP-4 | P1 | CLO3 | To Do | `next` moves presenting → done and first waiting → presenting; invalid transition → 409; tests |
| 9 | feat: check own position and leave queue | MVP-5 | P1 | CLO3 | To Do | Position and people ahead returned; only `waiting` entry can be deleted; tests |
| 10 | test: end-to-end core flow test and coverage ≥ 80% | MVP-6 | P1 | CLO1 | To Do | One test covers the full demo flow; coverage gate in CI |
| 11 | docs: README with run / test / demo guide and API examples | MVP-7 | P1 | CLO3 | To Do | Fresh clone → app runs by following README |
| 12 | feat: estimated waiting time | MVP-8 | P2 | CLO3 | To Do | `estimated_wait_minutes` = ahead × average duration (default 5); unit tests |
| 13 | feat: HTML queue page with auto-refresh | MVP-9 | P2 | CLO3 | To Do | `/s/{id}` renders queue, refreshes every 10 s |
| 14 | qa: MVP verification checklist and usability walkthrough | — | P1 | CLO1 | To Do | Checklist of 6 core flow steps passed; feedback from 2–3 students recorded |
| 15 | Telegram notifications | MVP-10 | P3 | CLO1 | (label `v2`, not on sprint) | — |
| 16 | LMS / SSO integration | MVP-11 | P3 | CLO1 | (label `v2`, not on sprint) | — |

## Planned API (v1)

| Method | Path | Who | MVP |
|---|---|---|---|
| POST | `/sessions` | Teacher | MVP-1 |
| GET | `/sessions/{id}` | Anyone | MVP-1 |
| POST | `/sessions/{id}/close` | Teacher (token) | MVP-1 |
| POST | `/sessions/{id}/entries` | Student | MVP-2 |
| GET | `/sessions/{id}/entries` | Anyone | MVP-3 |
| POST | `/sessions/{id}/next` | Teacher (token) | MVP-4 |
| PATCH | `/entries/{id}` | Teacher (token) | MVP-4 |
| GET | `/entries/{id}` | Student | MVP-5, MVP-8 |
| DELETE | `/entries/{id}` | Student (X-Student-Token) | MVP-5 |
| GET | `/s/{id}` | Anyone (HTML) | MVP-9 |
