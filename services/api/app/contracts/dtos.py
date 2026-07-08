from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LevelTileDTO(ContractModel):
    tile_id: str
    layer: int
    x: float
    y: float
    type: str
    slot_hash: str
    z_index: int
    rotation: float = 0.0
    group_key: str | None = None


class RuleProfileDTO(ContractModel):
    rule_profile_id: str
    version: str
    slot_capacity: int
    match_count: int
    cover_threshold: float
    fail_policy: dict[str, Any]
    revive_policy_id: str | None = None


class LevelConfigDTO(ContractModel):
    level_id: str
    level_version: str
    checksum: str
    rule_profile_id: str
    config_version: str
    asset_manifest: dict[str, Any]
    tiles: list[LevelTileDTO]


class MoveLogDTO(ContractModel):
    move_id: str
    session_id: str
    action: Literal["click", "prop", "revive", "shuffle", "undo"]
    client_seq: int
    tile_id: str | None = None
    layer: int | None = None
    x: float | None = None
    y: float | None = None
    type: str | None = None
    slot_hash: str
    created_at_ms: int
    payload: dict[str, Any] = Field(default_factory=dict)


class ConfigBundleDTO(ContractModel):
    namespace: str
    schema_json: dict[str, Any]
    value_json: dict[str, Any]
    version: str
    status: str
    checksum: str | None = None


CONTRACT_MODELS = (
    LevelConfigDTO,
    LevelTileDTO,
    MoveLogDTO,
    RuleProfileDTO,
    ConfigBundleDTO,
)
