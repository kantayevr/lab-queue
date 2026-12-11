# Repository & Task Board Setup — LabQueue

## 1. Repository structure

```
lab-queue/
├── README.md
├── pyproject.toml / requirements.txt
├── app/
│   ├── main.py            # FastAPI app, routers
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── crud.py            # queue logic (positions, transitions)
│   ├── database.py        # engine / session
│   └── templates/         # Jinja2 queue page (Should Have)
├── tests/
│   ├── test_sessions.py
│   ├── test_queue.py
│   └── test_transitions.py
├── docs/
│   ├── CHARTER.md
│   ├── MVP.md
│   ├── PRIOR_WORK.md
│   ├── WORKSPACE.md
│   ├── RESPONSIBILITIES.md
│   ├── BACKLOG.md
│   ├── research-notes.md
│   └── data-model-draft.md
└── .github/
    ├── pull_request_template.md
    ├── ISSUE_TEMPLATE/feature.md
    └── workflows/ci.yml
```

## 2. Branching & PR rules (Track B governance)

- `main` is **protected** (Settings → Branches → Branch protection rule / Ruleset):
  - Require a pull request before merging.
  - Require status checks to pass: `ci / test` (ruff + pytest + coverage ≥ 80%).
  - Require branches to be up to date before merging.
  - Block force pushes and deletions; **do not allow bypassing** (include administrators).
  - Required approvals = 0, because GitHub does not allow approving your own PR in a solo repo. Review is replaced by: mandatory CI + self-review checklist in the PR template + instructor review at the checkpoint.
- Work only in short-lived branches from `main`:
  - `feat/<issue>-<short-name>` — e.g. `feat/3-join-queue`
  - `fix/<issue>-<short-name>`, `docs/<issue>-...`, `chore/<issue>-...`, `test/<issue>-...`
- Commit messages follow Conventional Commits and reference the issue: `feat: add join queue endpoint (#3)`.
- PR title = `<type>: <summary> (#N)`, PR body contains `Closes #N` → the issue closes automatically and moves to Done.
- Merge method: **squash merge** (one commit per issue on `main`, easy to trace).

Traceability chain: **Charter section → MVP item → Issue → Branch → PR → Commit on `main`**.

## 3. Task board (GitHub Projects)

| Column | Meaning | Rule |
|---|---|---|
| Charter & Setup | Documentation and workspace tasks | — |
| To Do (MVP) | Ready issues with acceptance criteria | Only Must Have until they are all Done |
| In Progress | Currently being implemented | **WIP limit: 1** (solo) |
| Review / QA | PR opened, CI running, self-review checklist | Must have green CI |
| Done | PR merged, issue closed | Closed automatically by `Closes #N` |

Custom fields: **Priority** (P1 = Must, P2 = Should, P3 = Won't v1), **MVP ID** (MVP-1…MVP-12), **CLO Tag** (CLO1 / CLO3), **Due Date**, **Estimate** (hours).

Labels: `mvp`, `docs`, `setup`, `bug`, `test`, `v2`.

## 4. Progress checkpoints

- **Kickoff (day 1):** charter, MVP, baseline commit + tag `v0.0-baseline`, board populated.
- **Mid-sprint checkpoint:** verify PRIOR_WORK.md accuracy, check that only MVP issues are in progress, coverage report, demo of MVP-1…MVP-3 to the instructor.
- **Final:** all Must Have issues Done, tag `v1.0`, live demo + defense.
