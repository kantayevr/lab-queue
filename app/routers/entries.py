from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EntryStatus, QueueEntry
from app.queue import TransitionError, call_next, change_status, find_entry, list_entries, position_of
from app.routers.sessions import TeacherToken, get_session_or_404, require_teacher
from app.schemas import EntryCreate, EntryOut, EntryStatusUpdate, NextResult

router = APIRouter(tags=["queue"])

DbSession = Annotated[Session, Depends(get_db)]

ALREADY_IN_QUEUE = "Student is already in this session's queue"


def to_entry_out(db: Session, entry: QueueEntry) -> EntryOut:
    out = EntryOut.model_validate(entry)
    out.position = position_of(db, entry)
    if out.position is not None:
        out.people_ahead = out.position - 1
    return out


@router.post(
    "/sessions/{session_id}/entries",
    response_model=EntryOut,
    status_code=status.HTTP_201_CREATED,
)
def join_queue(session_id: int, payload: EntryCreate, db: DbSession):
    queue_session = get_session_or_404(session_id, db)
    if not queue_session.is_open:
        raise HTTPException(status.HTTP_409_CONFLICT, "Session is closed")
    if find_entry(db, session_id, payload.student_id) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, ALREADY_IN_QUEUE)

    entry = QueueEntry(
        session_id=session_id, student_name=payload.student_name, student_id=payload.student_id
    )
    db.add(entry)
    try:
        db.commit()
    except IntegrityError:  # two simultaneous requests for the same student
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, ALREADY_IN_QUEUE) from None
    db.refresh(entry)
    return to_entry_out(db, entry)


@router.get("/sessions/{session_id}/entries", response_model=list[EntryOut])
def view_queue(session_id: int, db: DbSession):
    """Whole queue in join order. Waiting students get positions 1..N, others get null."""
    get_session_or_404(session_id, db)
    result = []
    waiting_seen = 0
    for entry in list_entries(db, session_id):
        out = EntryOut.model_validate(entry)
        if entry.status == EntryStatus.WAITING:
            out.people_ahead = waiting_seen
            waiting_seen += 1
            out.position = waiting_seen
        result.append(out)
    return result


@router.post("/sessions/{session_id}/next", response_model=NextResult)
def next_student(session_id: int, db: DbSession, x_teacher_token: TeacherToken = None):
    """Teacher: current presenting student -> done, first waiting student -> presenting."""
    queue_session = get_session_or_404(session_id, db)
    require_teacher(queue_session, x_teacher_token)
    try:
        finished, presenting = call_next(db, session_id)
    except TransitionError as exc:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from None
    db.commit()
    return NextResult(
        finished=to_entry_out(db, finished) if finished else None,
        presenting=to_entry_out(db, presenting) if presenting else None,
    )


@router.patch("/entries/{entry_id}", response_model=EntryOut)
def update_entry_status(
    entry_id: int, payload: EntryStatusUpdate, db: DbSession, x_teacher_token: TeacherToken = None
):
    """Teacher: set status of one entry (waiting -> presenting/skipped, presenting -> done/skipped)."""
    entry = db.get(QueueEntry, entry_id)
    if entry is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    require_teacher(entry.session, x_teacher_token)
    try:
        change_status(db, entry, payload.status)
    except TransitionError as exc:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from None
    db.commit()
    db.refresh(entry)
    return to_entry_out(db, entry)
