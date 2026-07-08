from pydantic import BaseModel, Field


class LevelModuleStatus(BaseModel):
    module: str = "level"


class LevelTileDraft(BaseModel):
    tile_id: str
    layer: int
    x: float
    y: float
    type: str
    slot_hash: str
    z_index: int
    rotation: float = 0.0
    group_key: str | None = None


class LevelDraftPayload(BaseModel):
    title: str
    rule_profile_id: str
    tiles: list[LevelTileDraft] = Field(min_length=1)


class LevelPublishRequest(BaseModel):
    operator_id: str
    level_id: str


class LevelRolloutRequest(BaseModel):
    operator_id: str
    active_version: str
    gray_rule: dict[str, object] = Field(default_factory=dict)


class LevelRollbackRequest(BaseModel):
    operator_id: str
    target_version: str
