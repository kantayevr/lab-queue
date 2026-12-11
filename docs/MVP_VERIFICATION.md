# MVP Verification Checklist — LabQueue v1

Manual verification of the core user flow from [MVP.md](MVP.md) on a fresh local run (Swagger UI at http://127.0.0.1:8000/docs). The same flow is automated in `tests/test_e2e_core_flow.py`.

| Field | Value |
|---|---|
| Tester | Ramazan Kantayev |
| Date | 2026-12-12 |
| Commit tested | `e9fdced` (main after #11, PR #25) |
| Environment | Windows, Python 3.10.11, uvicorn, fresh `labqueue.db` |
| Automated tests | `pytest --cov=app` → 96 passed, coverage 100% |
| Test data | Session 1 "Capstone / Lab 1"; students Ali (241001), Dana (241002), Timur (241003) |

Result values: **Pass** / **Fail** (if Fail — create a `bug` issue and put its number in Notes).

## Core flow

| # | Step | MVP | Expected result | Actual result | Pass / Fail | Notes |
|---|---|---|---|---|---|---|
| 1 | `POST /sessions` with course, lab, date | MVP-1 | 201, `is_open: true`, `teacher_token` returned | 201, `id: 1`, `is_open: true`, `teacher_token` returned | Pass | |
| 2 | `POST /sessions/{id}/entries` for 3 students | MVP-2 | 201, positions 1, 2, 3, each gets `student_token` | 201 ×3: Ali, Dana, Timur got positions 1, 2, 3; `student_token` returned | Pass | Timur's token used successfully in step 8 |
| 3 | `GET /sessions/{id}/entries` | MVP-3 | 3 entries in join order, all `waiting`, positions 1..3 | 200, Ali / Dana / Timur in join order, all `waiting`, positions 1 / 2 / 3, `people_ahead` 0 / 1 / 2 | Pass | |
| 4 | `POST /sessions/{id}/next` with teacher token | MVP-4 | 1st student `presenting`, others move up (positions 1, 2) | 200, `finished: null`, Ali (id 1) `presenting`, `position: null` | Pass | Dana / Timur moved to positions 1 / 2 (see step 7) |
| 5 | `PATCH /entries/{id}` `{"status": "done"}` for the presenting student | MVP-4 | 200, status `done` | 200, Ali (id 1) `status: "done"` | Pass | |
| 6 | `POST /sessions/{id}/close` with teacher token | MVP-1 | 200, `is_open: false`; new join → 409 | 200, `is_open: false`; join "Late" (241099) → 409 "Session is closed" | Pass | |

## Student self-service

| # | Step | MVP | Expected result | Actual result | Pass / Fail | Notes |
|---|---|---|---|---|---|---|
| 7 | `GET /entries/{id}` for the last student | MVP-5 | Correct `position` and `people_ahead` | 200, Timur (id 3) `waiting`, `position: 2`, `people_ahead: 1` | Pass | After Ali finished |
| 8 | `DELETE /entries/{id}` with own `X-Student-Token` | MVP-5 | 204, entry removed, others move up | 204, Timur (id 3) removed with his own token | Pass | |

## Negative checks

| # | Step | Expected result | Actual result | Pass / Fail | Notes |
|---|---|---|---|---|---|
| 9 | Join the same student twice | 409 | 409 "Student is already in this session's queue" (Ali, 241001) | Pass | |
| 10 | `next` / `close` without teacher token | 403 | `next` → 403, `close` → 403 "Invalid or missing teacher token" | Pass | |
| 11 | `PATCH` `done` → `waiting` (forbidden transition) | 409 | 409 "Cannot change status from done to waiting" | Pass | |
| 12 | `DELETE` another student's entry with own token | 403 | 403 "Invalid or missing student token" (Timur's token on Dana's entry id 2) | Pass | Dana's entry not removed |
| 13 | `POST /sessions` with empty course | 422 | 422 `string_too_short`, field `course` | Pass | |
| 14 | `GET /sessions/999` | 404 | 404 "Session not found" | Pass | |

## Summary

- Steps passed: **14 / 14**
- Blocking (P1) defects found: **0**
- Conclusion: MVP core flow **works** without blocking defects (Success Criterion SC-4).
- Observation (not a defect): Swagger UI marks 403 / 404 / 409 responses as "Undocumented" because error responses are not declared in the OpenAPI schema. Possible improvement for a later iteration.
