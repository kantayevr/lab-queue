from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import QueueSession
from app.schemas import SessionCreate, SessionCreated, SessionOut
from app.security import generate_token, hash_token, verify_token

router = APIRouter(prefix="/sessions", tags=["sessions"])

DbSession = Annotated[Session, Depends(get_db)]
TeacherToken = Annotated[str | None, Header()]
StudentToken = Annotated[str | None, Header()]


def get_session_or_404(session_id: int, db: Session) -> QueueSession:
    queue_session = db.get(QueueSession, session_id)
    if queue_session is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Session not found")
    return queue_session


def require_teacher(queue_session: QueueSession, token: str | None) -> None:
    if not verify_token(token, queue_session.teacher_token_hash):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Invalid or missing teacher token")


@router.post("", response_model=SessionCreated, status_code=status.HTTP_201_CREATED)
def create_session(payload: SessionCreate, db: DbSession):
    token = generate_token()
    queue_session = QueueSession(
        course=payload.course,
        lab_name=payload.lab_name,
        date=payload.date,
        teacher_token_hash=hash_token(token),
    )
    db.add(queue_session)
    db.commit()
    db.refresh(queue_session)
    return SessionCreated(**SessionOut.model_validate(queue_session).model_dump(), teacher_token=token)


@router.get("/{session_id}", response_model=SessionOut)
def get_session(session_id: int, db: DbSession):
    return get_session_or_404(session_id, db)


@router.post("/{session_id}/close", response_model=SessionOut)
def close_session(
    session_id: int,
    db: DbSession,
    x_teacher_token: TeacherToken = None,
):
    queue_session = get_session_or_404(session_id, db)
    require_teacher(queue_session, x_teacher_token)
    if not queue_session.is_open:
        raise HTTPException(status.HTTP_409_CONFLICT, "Session is already closed")
    queue_session.is_open = False
    db.commit()
    db.refresh(queue_session)
    return queue_session
