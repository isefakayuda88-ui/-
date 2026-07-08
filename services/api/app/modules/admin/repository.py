from services.api.app.db.types import JsonDict, new_id, utc_now

AUDIT_EVENTS: list[JsonDict] = []


class AdminRepository:
    def record_audit(
        self,
        operator_id: str,
        action: str,
        resource_type: str,
        resource_id: str,
        before_json: JsonDict,
        after_json: JsonDict,
    ) -> JsonDict:
        event = {
            "audit_id": new_id(),
            "operator_id": operator_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "before_json": before_json,
            "after_json": after_json,
            "created_at": utc_now().isoformat(),
        }
        AUDIT_EVENTS.append(event)
        return event

    def list_audit_events(self) -> list[JsonDict]:
        return list(AUDIT_EVENTS)
