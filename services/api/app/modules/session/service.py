from datetime import UTC, datetime, timedelta
from hashlib import sha256

from services.api.app.core.errors import BusinessError
from services.api.app.db.types import JsonDict, new_id
from services.api.app.modules.level.service import TodayLevelService
from services.api.app.modules.session.repository import SessionRepository
from services.api.app.modules.session.schemas import SessionCreateRequest
from services.api.app.seeds.default_config import seed_state_transition


class ChallengeStateService:
    def __init__(self) -> None:
        self._transitions = seed_state_transition()

    def transition(self, from_state: str, to_state: str, context: JsonDict) -> str:
        for transition in self._transitions:
            if transition["from_state"] == from_state and transition["to_state"] == to_state:
                return to_state

        raise BusinessError(
            code="INVALID_STATE_TRANSITION",
            message=f"Illegal state transition: {from_state} -> {to_state}",
            status_code=409,
            details={"from_state": from_state, "to_state": to_state, "context": context},
        )


class SessionService:
    def __init__(self) -> None:
        self._repository = SessionRepository()

    def create_session(self, payload: SessionCreateRequest) -> JsonDict:
        today_level = TodayLevelService().get_today_level()
        level_config = today_level["level_config"]
        session_id = new_id()
        seed = new_id()
        expires_at = datetime.now(UTC) + timedelta(hours=2)
        token_sig = sha256(
            f"{session_id}:{payload.user_id}:{level_config['level_version']}:{seed}".encode()
        ).hexdigest()
        session = {
            "session_id": session_id,
            "user_id": payload.user_id,
            "level_id": level_config["level_id"],
            "level_version": level_config["level_version"],
            "seed": seed,
            "token_sig": token_sig,
            "expires_at": expires_at.isoformat(),
            "status": "NOT_STARTED",
            "level_config": level_config,
            "created_at": datetime.now(UTC).isoformat(),
        }
        return self._repository.save_session(session)
