from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class EventLog(SQLModel, table=True):
    __tablename__ = "event_log"

    event_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str | None = Field(default=None, index=True)
    session_id: str | None = Field(default=None, index=True)
    event_name: str = Field(index=True)
    event_payload: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    trace_id: str | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=utc_now)
