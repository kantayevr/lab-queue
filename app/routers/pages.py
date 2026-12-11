from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EntryStatus, QueueSession
from app.routers.entries import view_queue

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")

DbSession = Annotated[Session, Depends(get_db)]
REFRESH_SECONDS = 10


@router.get("/s/{session_id}", response_class=HTMLResponse)
def queue_page(session_id: int, request: Request, db: DbSession):
    """Public live queue page (auto-refresh every 10 seconds)."""
    queue_session = db.get(QueueSession, session_id)
    if queue_session is None:
        return templates.TemplateResponse(
            request, "queue.html", {"session": None, "refresh_seconds": REFRESH_SECONDS}, status_code=404
        )
    entries = view_queue(session_id, db)
    presenting = next((e for e in entries if e.status == EntryStatus.PRESENTING), None)
    waiting_count = sum(1 for e in entries if e.status == EntryStatus.WAITING)
    return templates.TemplateResponse(
        request,
        "queue.html",
        {
            "session": queue_session,
            "entries": entries,
            "presenting": presenting,
            "waiting_count": waiting_count,
            "refresh_seconds": REFRESH_SECONDS,
        },
    )
