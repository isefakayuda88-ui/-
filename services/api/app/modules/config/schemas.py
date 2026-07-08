from typing import Any

from pydantic import BaseModel, Field


class ConfigModuleStatus(BaseModel):
    module: str = "config"


class ConfigPublishRequest(BaseModel):
    operator_id: str
    version: str
    schema_json: dict[str, Any]
    value_json: dict[str, Any]
    gray_rule: dict[str, Any] = Field(default_factory=dict)
    effective_at: str | None = None


class ConfigRollbackRequest(BaseModel):
    operator_id: str
    target_version: str
