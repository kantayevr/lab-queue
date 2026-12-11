# Individual Responsibilities (RACI) — LabQueue

The project is done **solo** (approved by the instructor). One person therefore holds all delivery roles; the instructor is the approving stakeholder. Roles are still separated so that each type of work has a clear owner, artifact and evidence.

**R** — Responsible (does the work), **A** — Accountable (approves), **C** — Consulted, **I** — Informed.

## Roles held by the developer

| Role ("hat") | Responsibility | Key artifacts | CLO |
|---|---|---|---|
| Product Owner / Lead | Problem, scope, MVP, priorities, timeline | CHARTER.md, MVP.md, board priorities | CLO1 |
| Backend Developer | API, data model, queue logic | `app/`, PRs for MVP-1…MVP-6, MVP-8 | CLO3 |
| QA Engineer | Test design, automated tests, MVP verification checklist, bug reports | `tests/`, coverage report, `bug` issues | CLO1, CLO3 |
| Repo / DevOps | Repository structure, branch protection, CI, templates | `.github/`, WORKSPACE.md | CLO3 |
| Release / Docs | README, PRIOR_WORK.md, final submission package, demo | README.md, PRIOR_WORK.md, tag `v1.0` | CLO1, CLO3 |

## RACI matrix

| Activity / Deliverable | Ramazan Kantayev (Developer) | Instructor | Students (users) |
|---|---|---|---|
| Problem statement & Charter | R | A | C |
| Agreed MVP & scope changes | R | A | C |
| Prior-Work Snapshot & baseline tag | R, A | I | — |
| Repository, branch protection, CI | R, A | I | — |
| Task board & backlog | R, A | I | — |
| Implementation of MVP items | R, A | I | — |
| Automated tests & coverage ≥ 80% | R, A | I | — |
| Usability walkthrough of the queue flow | R | I | C |
| Mid-sprint checkpoint | R | A | — |
| Final demo & defense | R | A | I |

## Continuity plan (handoff / unavailability)

Because the bus factor is 1, continuity is ensured by documentation rather than by a backup teammate:

- Every task is a GitHub issue with acceptance criteria, so anyone can pick up an issue without asking.
- README contains run, test and demo instructions (`uvicorn`, `pytest`).
- `main` is always green and deployable (protected branch + CI), so unfinished work never blocks the demo.
- WIP limit = 1: at most one unfinished branch exists at any time.
- If the developer is unavailable for 24 h, Should Have items (MVP-8, MVP-9) are dropped first; Must Have scope is not changed without the instructor's approval (documented as a scope trade-off in the issue).
