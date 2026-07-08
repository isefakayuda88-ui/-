from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_log"

    audit_id: str = Field(default_factory=new_id, primary_key=True)
    operator_id: str = Field(index=True)
    action: str = Field(index=True)
    resource_type: str = Field(index=True)
    resource_id: str = Field(index=True)
    before_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    after_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    trace_id: str | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=utc_now)
