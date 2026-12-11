# Project Charter — LabQueue

**Lab Defense & Assignment Submission Queue Service**

| Field | Value |
|---|---|
| Author / Owner | Ramazan Kantayev (group SE-2418) |
| Team size | 1 (solo project, approved by the instructor) |
| Competition track | Track B — Engineering Governance & Zero-Defect Challenge |
| Tech stack | Python 3.12, FastAPI, SQLAlchemy, SQLite, Pydantic, pytest, GitHub Actions |
| Charter version / date | v1.0 — 2026-12-08 |

---

## 1. Problem Statement

During lab defenses and assignment submissions, students gather at the classroom door and form an informal "live" queue. Nobody knows their exact position or how long they will wait, people jump the line or argue about who was first, and the instructor has no overview of who is waiting, who is presenting and who has already finished. As a result, students waste time standing in the corridor and the instructor loses time managing the crowd instead of evaluating work.

**LabQueue** provides a single source of truth for the queue: the instructor opens a session, students join it from their phone or laptop, and everyone sees their position and status in real time.

## 2. Stakeholders

| Stakeholder | Role / Interest | Influence | Engagement Strategy |
|---|---|---|---|
| Instructor (course teacher) / Product Owner | Approves the charter and MVP, evaluates CLO1/CLO3 evidence; as a user — opens sessions and calls the next student | High | Charter approval, progress demo at the checkpoint, final live demo |
| Developer (Ramazan Kantayev) | Plans, implements, tests and documents the system; owns the repository and the board | High | Daily work through the task board, issues and pull requests |
| Students (end users) | Want to join a queue quickly, see their position and avoid waiting at the door | Medium | Short feedback from 2–3 groupmates on the MVP flow (usability walkthrough) |
| Teaching assistants (optional users) | May run lab sessions instead of the instructor | Low | Informed through README usage guide |

## 3. Objectives

- **Academic objective:** demonstrate project initiation, MVP scoping, repository and task board governance, and traceability (Charter → Issue → PR → Commit) in line with CLO1 and CLO3.
- **Product objective:** deliver a working REST API (with a minimal web page) that lets an instructor open a queue session and lets students join it, see their position and status (`waiting` → `presenting` → `done` / `skipped`).
- **Quality objective (Track B):** every change reaches `main` only through a pull request with green CI (lint + automated tests), with no direct pushes after the baseline commit.

## 4. Scope

### In-Scope (this project and MVP)
- Instructor creates a queue session (course, lab name, date) and receives a secret teacher token.
- Instructor closes the session; joining a closed session is rejected.
- Student joins the queue with name and student ID; duplicate entries for the same student in one session are rejected.
- Student can leave the queue.
- Public view of the queue with positions and statuses.
- Student checks own position by entry ID.
- Instructor calls the next student (`presenting`) and marks entries as `done` or `skipped`.
- Estimated waiting time based on the average defense duration (Should Have).
- Minimal HTML page that shows the live queue (Should Have).
- SQLite persistence, automated tests (pytest), CI on GitHub Actions.
- Repository documentation: README.md, docs/CHARTER.md, docs/MVP.md, docs/PRIOR_WORK.md, docs/WORKSPACE.md, docs/RESPONSIBILITIES.md, docs/BACKLOG.md.

### Out-of-Scope (excluded from the current version)
- Telegram / e-mail / push notifications.
- Integration with the university LMS (Moodle etc.) and the official schedule.
- University SSO / full user accounts with passwords.
- Native iOS / Android applications.
- Priority queues, multiple instructors per session, grading inside the system.
- Analytics and statistics across semesters.
- Production deployment with high availability (local / single demo instance only).

## 5. Success Criteria (measurable)

| # | Criterion | How it is measured / evidence |
|---|---|---|
| SC-1 | Charter & MVP approved | Instructor accepts CHARTER.md and MVP.md with no open scope issues |
| SC-2 | Workspace ready | Repository with protected `main`, CI workflow, PR template and task board with all columns exist; link in README |
| SC-3 | 100% of Must Have MVP items done | All `MVP` Must Have issues are in **Done**, each closed by a merged PR |
| SC-4 | Core flow works without blocking defects | Demo: create session → 3 students join → call next → mark done → positions update; 0 open P1 bugs |
| SC-5 | Automated quality gate | CI is green on `main`; test coverage of `app/` ≥ 80% (pytest-cov report) |
| SC-6 | Full traceability | 100% of merged PRs reference an issue (`Closes #N`); 0 direct pushes to `main` after the baseline commit (checked via commit history / branch protection) |
| SC-7 | Baseline recorded | PRIOR_WORK.md contains snapshot date, baseline commit hash and list of pre-existing materials |
