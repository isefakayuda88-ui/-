from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class ReplayJob(SQLModel, table=True):
    __tablename__ = "replay_job"

    replay_job_id: str = Field(default_factory=new_id, primary_key=True)
    session_id: str = Field(index=True)
    status: str = Field(default="queued", index=True)
    result_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    created_at: datetime = Field(default_factory=utc_now)
