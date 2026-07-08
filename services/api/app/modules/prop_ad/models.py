from datetime import datetime

from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class PropPolicy(SQLModel, table=True):
    __tablename__ = "prop_policy"

    prop_policy_id: str = Field(default_factory=new_id, primary_key=True)
    user_segment: str = Field(default="all", index=True)
    level_type: str = Field(default="daily", index=True)
    prop_type: str = Field(index=True)
    free_quota: int = Field(default=0)
    daily_cap: int = Field(default=0)
    session_cap: int = Field(default=0)
    ad_required: bool = Field(default=False)
    config_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="draft", index=True)
    version: str = Field(default="v1", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class AdPolicy(SQLModel, table=True):
    __tablename__ = "ad_policy"

    ad_policy_id: str = Field(default_factory=new_id, primary_key=True)
    user_segment: str = Field(default="all", index=True)
    level_type: str = Field(default="daily", index=True)
    ad_unit: str = Field(index=True)
    daily_cap: int
    session_cap: int
    reward_config: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    frequency_config: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="draft", index=True)
    version: str = Field(default="v1", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class PityPolicy(SQLModel, table=True):
    __tablename__ = "pity_policy"

    pity_policy_id: str = Field(default_factory=new_id, primary_key=True)
    user_segment: str = Field(default="all", index=True)
    level_type: str = Field(default="daily", index=True)
    trigger_rule: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    grant_config: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="draft", index=True)
    version: str = Field(default="v1", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class RewardGrant(SQLModel, table=True):
    __tablename__ = "reward_grant"
    __table_args__ = (UniqueConstraint("request_id", name="uq_reward_grant_request_id"),)

    grant_id: str = Field(default_factory=new_id, primary_key=True)
    request_id: str = Field(index=True)
    user_id: str = Field(index=True)
    session_id: str | None = Field(default=None, index=True)
    reward_type: str
    reward_payload: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="pending", index=True)
    created_at: datetime = Field(default_factory=utc_now)
