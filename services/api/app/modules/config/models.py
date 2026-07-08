from datetime import datetime

from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class ConfigSchema(SQLModel, table=True):
    __tablename__ = "config_schema"
    __table_args__ = (UniqueConstraint("namespace", "version", name="uq_config_schema_version"),)

    schema_id: str = Field(default_factory=new_id, primary_key=True)
    namespace: str = Field(index=True)
    version: str = Field(index=True)
    schema_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="draft", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class ConfigBundle(SQLModel, table=True):
    __tablename__ = "config_bundle"
    __table_args__ = (UniqueConstraint("namespace", "version", name="uq_config_bundle_version"),)

    bundle_id: str = Field(default_factory=new_id, primary_key=True)
    namespace: str = Field(index=True)
    schema_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    value_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    version: str = Field(index=True)
    status: str = Field(default="draft", index=True)
    gray_rule: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    effective_at: datetime | None = None
    rollback_from: str | None = None
    checksum: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ConfigPublishRecord(SQLModel, table=True):
    __tablename__ = "config_publish_record"

    record_id: str = Field(default_factory=new_id, primary_key=True)
    namespace: str = Field(index=True)
    from_version: str | None = None
    to_version: str = Field(index=True)
    action: str = Field(index=True)
    gray_rule: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    operator_id: str
    created_at: datetime = Field(default_factory=utc_now)


class RuleProfile(SQLModel, table=True):
    __tablename__ = "rule_profile"

    rule_profile_id: str = Field(default_factory=new_id, primary_key=True)
    name: str
    version: str = Field(index=True)
    slot_capacity: int
    match_count: int
    cover_threshold: float
    fail_policy: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    revive_policy_id: str | None = None
    status: str = Field(default="draft", index=True)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class StateTransition(SQLModel, table=True):
    __tablename__ = "state_transition"

    transition_id: str = Field(default_factory=new_id, primary_key=True)
    rule_profile_id: str | None = Field(default=None, foreign_key="rule_profile.rule_profile_id")
    from_state: str = Field(index=True)
    to_state: str = Field(index=True)
    guard_config: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    effect_config: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    enabled: bool = Field(default=True)
    created_at: datetime = Field(default_factory=utc_now)
