from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import EntryStatus


class SessionCreate(BaseModel):
    course: str = Field(min_length=1, max_length=100, examples=["SQAT"])
    lab_name: str = Field(min_length=1, max_length=100, examples=["Lab 3"])
    date: date


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    course: str
    lab_name: str
    date: date
    is_open: bool
    created_at: datetime


class SessionCreated(SessionOut):
    teacher_token: str = Field(description="Shown only once. Send it in the X-Teacher-Token header.")


class EntryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    student_name: str = Field(min_length=1, max_length=100, examples=["Ramazan Kantayev"])
    student_id: str = Field(min_length=1, max_length=50, examples=["241079"])


class EntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    student_name: str
    student_id: str
    status: EntryStatus
    joined_at: datetime
    position: int | None = Field(
        default=None, description="Place among waiting students, null if not waiting"
    )
    people_ahead: int | None = None
    estimated_wait_minutes: int | None = Field(
        default=None, description="People ahead x average defense duration, null if not waiting"
    )


class EntryCreated(EntryOut):
    student_token: str = Field(description="Shown only once. Send it in the X-Student-Token header to leave.")


class EntryStatusUpdate(BaseModel):
    status: EntryStatus = Field(description="presenting, done or skipped")


class NextResult(BaseModel):
    finished: EntryOut | None = Field(description="Student who was presenting and is now done")
    presenting: EntryOut | None = Field(description="Student who is called now, null if nobody is waiting")
