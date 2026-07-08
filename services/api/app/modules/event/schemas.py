from typing import Any

from pydantic import BaseModel, Field


class EventModuleStatus(BaseModel):
    module: str = "event"


class EventItem(BaseModel):
    event_name: str
    event_payload: dict[str, Any] = Field(default_factory=dict)
    user_id: str | None = None
    session_id: str | None = None


class EventBatchRequest(BaseModel):
    events: list[EventItem] = Field(min_length=1)
