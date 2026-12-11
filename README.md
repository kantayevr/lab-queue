# LabQueue — queue for lab defenses and assignment submissions

Instructor opens a queue session, students join it and see their position and status (`waiting` → `presenting` → `done` / `skipped`) instead of crowding at the door.

**Author:** Ramazan Kantayev, SE-2418 · **Track:** B — Engineering Governance & Zero-Defect · **Stack:** Python 3.12, FastAPI, SQLAlchemy, SQLite, pytest

## Documentation

- [Project Charter](docs/CHARTER.md)
- [Agreed MVP](docs/MVP.md)
- [Prior-Work Snapshot](docs/PRIOR_WORK.md)
- [Repository & Task Board Setup](docs/WORKSPACE.md)
- [Individual Responsibilities (RACI)](docs/RESPONSIBILITIES.md)
- [Backlog & planned API](docs/BACKLOG.md)
- Task board: https://github.com/users/kantayevr/projects/1

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# API docs: http://127.0.0.1:8000/docs
```

## Run tests

```bash
pytest --cov=app --cov-report=term-missing
```

## Contribution rules

No direct pushes to `main`. Branch `feat/<issue>-<name>` → PR with `Closes #N` → green CI → squash merge. See [WORKSPACE.md](docs/WORKSPACE.md).
