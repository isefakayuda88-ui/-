from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class RiskPolicy(SQLModel, table=True):
    __tablename__ = "risk_policy"

    risk_policy_id: str = Field(default_factory=new_id, primary_key=True)
    policy_key: str = Field(index=True)
    threshold_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    action_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="draft", index=True)
    version: str = Field(default="v1", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class RiskCase(SQLModel, table=True):
    __tablename__ = "risk_case"

    risk_case_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(index=True)
    session_id: str | None = Field(default=None, index=True)
    risk_score: float
    reason_code: str = Field(index=True)
    evidence_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="open", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class GhostLimitRecord(SQLModel, table=True):
    __tablename__ = "ghost_limit_record"

    ghost_limit_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(index=True)
    reason_code: str = Field(index=True)
    active: bool = Field(default=True, index=True)
    applied_at: datetime = Field(default_factory=utc_now)
    released_at: datetime | None = None
    operator_id: str | None = None
    evidence_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
