from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class GameSession(SQLModel, table=True):
    __tablename__ = "game_session"

    session_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(index=True)
    level_id: str = Field(index=True)
    level_version: str = Field(index=True)
    seed: str
    token_sig: str
    expires_at: datetime
    status: str = Field(default="NOT_STARTED", index=True)
    config_version: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class MoveLogArchive(SQLModel, table=True):
    __tablename__ = "move_log_archive"

    archive_id: str = Field(default_factory=new_id, primary_key=True)
    session_id: str = Field(index=True)
    payload_uri: str
    payload_checksum: str
    slot_state_hash: str
    compressed: bool = Field(default=True)
    meta_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    created_at: datetime = Field(default_factory=utc_now)


class VerifyResult(SQLModel, table=True):
    __tablename__ = "verify_result"

    result_id: str = Field(default_factory=new_id, primary_key=True)
    session_id: str = Field(index=True)
    verified: bool = Field(default=False, index=True)
    failure_code: str | None = Field(default=None, index=True)
    failure_detail: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    replay_hash: str
    created_at: datetime = Field(default_factory=utc_now)


class IdempotencyKey(SQLModel, table=True):
    __tablename__ = "idempotency_key"

    request_id: str = Field(primary_key=True)
    user_id: str | None = Field(default=None, index=True)
    scope: str = Field(index=True)
    response_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    expires_at: datetime
    created_at: datetime = Field(default_factory=utc_now)
