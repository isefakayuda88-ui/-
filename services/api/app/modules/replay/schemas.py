from typing import Any

from pydantic import BaseModel, Field


class ReplayModuleStatus(BaseModel):
    module: str = "replay"


class MoveLogItem(BaseModel):
    move_id: str
    session_id: str
    action: str
    client_seq: int
    tile_id: str | None = None
    layer: int | None = None
    x: float | None = None
    y: float | None = None
    type: str | None = None
    slot_hash: str
    created_at_ms: int
    payload: dict[str, Any] = Field(default_factory=dict)


class MoveLogUploadRequest(BaseModel):
    request_id: str
    moves: list[MoveLogItem] = Field(min_length=1)
