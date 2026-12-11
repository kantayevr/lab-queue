from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EntryStatus, QueueEntry
from app.queue import (
    TransitionError,
    average_duration_minutes,
    call_next,
    change_status,
    estimated_wait_minutes,
    find_entry,
    list_entries,
    position_of,
)
from app.routers.sessions import StudentToken, TeacherToken, get_session_or_404, require_teacher
from app.schemas import EntryCreate, EntryCreated, EntryOut, EntryStatusUpdate, NextResult
from app.security import generate_token, hash_token, verify_token

router = APIRouter(tags=["queue"])

DbSession = Annotated[Session, Depends(get_db)]

ALREADY_IN_QUEUE = "Student is already in this session's queue"


def get_entry_or_404(entry_id: int, db: Session) -> QueueEntry:
    entry = db.get(QueueEntry, entry_id)
    if entry is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return entry


def to_entry_out(db: Session, entry: QueueEntry) -> EntryOut:
    out = EntryOut.model_validate(entry)
    out.position = position_of(db, entry)
    if out.position is not None:
        out.people_ahead = out.position - 1
        out.estimated_wait_minutes = estimated_wait_minutes(
            out.people_ahead, average_duration_minutes(db, entry.session_id)
        )
    return out


@router.post(
    "/sessions/{session_id}/entries",
    response_model=EntryCreated,
    status_code=status.HTTP_201_CREATED,
)
def join_queue(session_id: int, payload: EntryCreate, db: DbSession):
    queue_session = get_session_or_404(session_id, db)
    if not queue_session.is_open:
        raise HTTPException(status.HTTP_409_CONFLICT, "Session is closed")
    if find_entry(db, session_id, payload.student_id) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, ALREADY_IN_QUEUE)

    token = generate_token()
    entry = QueueEntry(
        session_id=session_id,
        student_name=payload.student_name,
        student_id=payload.student_id,
        student_token_hash=hash_token(token),
    )
    db.add(entry)
    try:
        db.commit()
    except IntegrityError:  # two simultaneous requests for the same student
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, ALREADY_IN_QUEUE) from None
    db.refresh(entry)
    return EntryCreated(**to_entry_out(db, entry).model_dump(), student_token=token)


@router.get("/sessions/{session_id}/entries", response_model=list[EntryOut])
def view_queue(session_id: int, db: DbSession):
    """Whole queue in join order. Waiting students get positions 1..N, others get null."""
    get_session_or_404(session_id, db)
    average = average_duration_minutes(db, session_id)
    result = []
    waiting_seen = 0
    for entry in list_entries(db, session_id):
        out = EntryOut.model_validate(entry)
        if entry.status == EntryStatus.WAITING:
            out.people_ahead = waiting_seen
            out.estimated_wait_minutes = estimated_wait_minutes(waiting_seen, average)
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
    entry = get_entry_or_404(entry_id, db)
    require_teacher(entry.session, x_teacher_token)
    try:
        change_status(db, entry, payload.status)
    except TransitionError as exc:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from None
    db.commit()
    db.refresh(entry)
    return to_entry_out(db, entry)


@router.get("/entries/{entry_id}", response_model=EntryOut)
def my_position(entry_id: int, db: DbSession):
    """Student: current status, position and number of people ahead."""
    return to_entry_out(db, get_entry_or_404(entry_id, db))


@router.delete("/entries/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def leave_queue(entry_id: int, db: DbSession, x_student_token: StudentToken = None):
    """Student: leave the queue. Only possible while waiting; requires X-Student-Token from join."""
    entry = get_entry_or_404(entry_id, db)
    if not entry.student_token_hash or not verify_token(x_student_token, entry.student_token_hash):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Invalid or missing student token")
    if entry.status != EntryStatus.WAITING:
        raise HTTPException(status.HTTP_409_CONFLICT, "Only a waiting student can leave the queue")
    db.delete(entry)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
