from datetime import datetime

from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class LevelConfig(SQLModel, table=True):
    __tablename__ = "level_config"
    __table_args__ = (UniqueConstraint("level_id", "level_version", name="uq_level_version"),)

    config_id: str = Field(default_factory=new_id, primary_key=True)
    level_id: str = Field(index=True)
    level_version: str = Field(index=True)
    level_type: str = Field(default="daily", index=True)
    rule_profile_id: str = Field(index=True)
    checksum: str = Field(index=True)
    status: str = Field(default="draft", index=True)
    config_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    asset_manifest_json: JsonDict = Field(
        default_factory=dict,
        sa_column=Column(JSON, nullable=False),
    )
    immutable_after_publish: bool = Field(default=True)
    published_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)


class LevelTile(SQLModel, table=True):
    __tablename__ = "level_tile"
    __table_args__ = (
        UniqueConstraint("level_id", "level_version", "tile_id", name="uq_level_tile_version"),
    )

    tile_pk: str = Field(default_factory=new_id, primary_key=True)
    level_id: str = Field(index=True)
    level_version: str = Field(index=True)
    tile_id: str = Field(index=True)
    tile_type: str = Field(index=True)
    x: float
    y: float
    layer: int = Field(index=True)
    z_index: int
    rotation: float = Field(default=0.0)
    group_key: str | None = Field(default=None, index=True)
    slot_hash: str
    extra_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))


class LevelRolloutPolicy(SQLModel, table=True):
    __tablename__ = "level_rollout_policy"

    rollout_id: str = Field(default_factory=new_id, primary_key=True)
    level_id: str = Field(index=True)
    active_version: str = Field(index=True)
    gray_rule: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="inactive", index=True)
    rollback_from: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class LevelSolverReport(SQLModel, table=True):
    __tablename__ = "level_solver_report"

    report_id: str = Field(default_factory=new_id, primary_key=True)
    draft_id: str = Field(index=True)
    level_id: str | None = Field(default=None, index=True)
    level_version: str | None = Field(default=None, index=True)
    solvable: bool
    deadlock_rate: float
    avg_steps: float
    slot_peak: int
    prop_dependency: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    status: str = Field(default="pending", index=True)
    created_at: datetime = Field(default_factory=utc_now)


class LevelPublishApproval(SQLModel, table=True):
    __tablename__ = "level_publish_approval"

    approval_id: str = Field(default_factory=new_id, primary_key=True)
    draft_id: str = Field(index=True)
    approver_user_id: str = Field(index=True)
    status: str = Field(default="pending", index=True)
    comment: str | None = None
    approved_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)
