from copy import deepcopy

from services.api.app.db.types import JsonDict

SESSIONS: dict[str, JsonDict] = {}
IDEMPOTENCY_RESPONSES: dict[str, JsonDict] = {}
MOVE_LOG_ARCHIVES: dict[str, JsonDict] = {}
VERIFY_RESULTS: dict[str, JsonDict] = {}


class SessionRepository:
    def save_session(self, session: JsonDict) -> JsonDict:
        SESSIONS[str(session["session_id"])] = deepcopy(session)
        return deepcopy(session)

    def get_session(self, session_id: str) -> JsonDict | None:
        session = SESSIONS.get(session_id)
        return deepcopy(session) if session else None

    def update_session(self, session_id: str, **updates: object) -> JsonDict | None:
        session = SESSIONS.get(session_id)
        if session is None:
            return None
        session.update(updates)
        return deepcopy(session)

    def get_idempotent_response(self, request_id: str) -> JsonDict | None:
        response = IDEMPOTENCY_RESPONSES.get(request_id)
        return deepcopy(response) if response else None

    def save_idempotent_response(self, request_id: str, response: JsonDict) -> JsonDict:
        IDEMPOTENCY_RESPONSES[request_id] = deepcopy(response)
        return deepcopy(response)

    def save_move_archive(self, archive: JsonDict) -> JsonDict:
        MOVE_LOG_ARCHIVES[str(archive["archive_id"])] = deepcopy(archive)
        return deepcopy(archive)

    def save_verify_result(self, result: JsonDict) -> JsonDict:
        VERIFY_RESULTS[str(result["result_id"])] = deepcopy(result)
        return deepcopy(result)
