# Prior-Work Snapshot — LabQueue

This document records the **baseline state** of the project before the first sprint started. Everything listed here existed *before* sprint work; everything after the baseline commit is new work tracked on the task board.

| Field | Value |
|---|---|
| Snapshot date | 2026-12-08 |
| Repository | `https://github.com/<your-username>/lab-queue` |
| Baseline branch / commit | `main` @ `<BASELINE_COMMIT_HASH>` — "chore: initial repository setup (docs + CI skeleton)" |
| Baseline tag | `v0.0-baseline` |
| Author | Ramazan Kantayev (SE-2418) |

> How to verify: `git checkout v0.0-baseline` (or the hash above) — the repository at that point contains only documentation, CI configuration and an empty `app/` skeleton, no queue logic.

## Work completed prior to start

| Item | Status | Location |
|---|---|---|
| Problem observation: informal queues at lab defenses (crowd at the door, disputes about order, unknown waiting time) | Done — written notes | `docs/research-notes.md` |
| Topic approval and permission to work solo | Received from the instructor | — |
| Tech stack selection: Python 3.12, FastAPI, SQLAlchemy + SQLite, pytest, GitHub Actions | Done | this file, README |
| Draft data model (Session, QueueEntry, statuses) | Draft | `docs/data-model-draft.md` |
| Project Charter and Agreed MVP | Draft v1.0, awaiting approval | `docs/CHARTER.md`, `docs/MVP.md` |
| Application code | **Not started** (empty skeleton only) | `app/` |

## Draft data model (baseline)

- **Session:** `id`, `course`, `lab_name`, `date`, `teacher_token` (hashed), `is_open`, `created_at`
- **QueueEntry:** `id`, `session_id`, `student_name`, `student_id`, `status` (`waiting` / `presenting` / `done` / `skipped`), `joined_at`, `started_at`, `finished_at`
- Constraint: unique (`session_id`, `student_id`)

## Initial risks at kickoff

| Risk | Impact | Mitigation |
|---|---|---|
| Solo developer — no peer reviewer for PRs | Defects reach `main` | Required CI checks (ruff + pytest + coverage), self-review checklist in PR template, review at instructor checkpoint |
| Limited time around exams | Must Have items not finished | Strict MoSCoW scope, WIP limit = 1, Should Have only after all Must Have |
| Scope creep (notifications, LMS) | Missed deadline | Out-of-scope list in charter; new ideas go to a `v2` label, not to the sprint |
| Concurrent joins → wrong positions | Incorrect queue order | Positions computed from `joined_at` + DB unique constraint; tests for ordering and duplicates |
| Single point of knowledge (bus factor = 1) | Nobody can continue the work | README run guide, issues with acceptance criteria, everything in the repository |
