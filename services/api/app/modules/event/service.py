from services.api.app.core.errors import BusinessError
from services.api.app.db.types import JsonDict, utc_now
from services.api.app.modules.event.schemas import EventBatchRequest

ALLOWED_EVENTS = {
    "app_open",
    "level_start",
    "tile_click",
    "tile_eliminate",
    "slot_full",
    "prop_click",
    "ad_request",
    "ad_complete",
    "level_success",
    "verify_result",
    "share_click",
}
EVENT_LOGS: list[JsonDict] = []


class EventService:
    def batch_collect(self, payload: EventBatchRequest) -> JsonDict:
        rejected = [
            event.event_name
            for event in payload.events
            if event.event_name not in ALLOWED_EVENTS
        ]
        if rejected:
            raise BusinessError(
                code="EVENT_NOT_ALLOWED",
                message="Event name is not in the configured allowlist.",
                status_code=422,
                details={"events": rejected},
            )

        for event in payload.events:
            EVENT_LOGS.append(
                {
                    "event_name": event.event_name,
                    "event_payload": event.event_payload,
                    "user_id": event.user_id,
                    "session_id": event.session_id,
                    "created_at": utc_now().isoformat(),
                }
            )
        return {"accepted": len(payload.events)}
