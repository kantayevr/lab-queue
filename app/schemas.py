from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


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
