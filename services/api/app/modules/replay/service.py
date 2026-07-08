import json
from datetime import UTC, datetime
from hashlib import sha256

from services.api.app.game_rules.cover import CoverDetector
from services.api.app.game_rules.models import SlotState, TileState
from services.api.app.game_rules.slot import SlotBuffer
from services.api.app.modules.replay.schemas import MoveLogItem, MoveLogUploadRequest
from services.api.app.modules.session.repository import SessionRepository
from services.api.app.seeds.default_config import seed_rule_profile

VERIFY_TASKS: dict[str, dict[str, object]] = {}


class ReplayVerifier:
    def __init__(self) -> None:
        self._repository = SessionRepository()

    def verify(self, session_id: str, move_log: list[dict[str, object]]) -> dict[str, object]:
        session = self._repository.get_session(session_id)
        if session is None:
            return self._failed(session_id, "SESSION_NOT_FOUND")

        if datetime.fromisoformat(str(session["expires_at"])) < datetime.now(UTC):
            return self._failed(session_id, "SESSION_EXPIRED")

        level_config = session["level_config"]
        board = [
            TileState(
                tile_id=str(tile["tile_id"]),
                type=str(tile["type"]),
                x=float(tile["x"]),
                y=float(tile["y"]),
                layer=int(tile["layer"]),
                z_index=int(tile["z_index"]),
                slot_hash=str(tile["slot_hash"]),
            )
            for tile in level_config["tiles"]
        ]
        rule_profile = seed_rule_profile()
        slot = SlotBuffer(
            SlotState(
                capacity=int(rule_profile["slot_capacity"]),
                match_count=int(rule_profile["match_count"]),
            )
        )

        for raw_move in sorted(move_log, key=lambda item: int(item["client_seq"])):
            move = MoveLogItem(**raw_move)
            if move.session_id != session_id:
                return self._failed(session_id, "SESSION_ID_MISMATCH")
            if move.action != "click" or not move.tile_id:
                return self._failed(session_id, "UNSUPPORTED_MOVE")

            tile = self._find_tile(board, move.tile_id)
            if tile is None:
                return self._failed(session_id, "ILLEGAL_TILE")
            if not self._move_matches_tile(move, tile):
                return self._failed(session_id, "TILE_FIELD_MISMATCH")
            if not CoverDetector.can_click(tile, board, float(rule_profile["cover_threshold"])):
                return self._failed(session_id, "COVERED_TILE")

            try:
                slot.apply_click(tile)
            except ValueError:
                return self._failed(session_id, "SLOT_STATE_MISMATCH")

        unfinished = [tile.tile_id for tile in board if not tile.removed]
        if unfinished:
            return self._failed(session_id, "INCOMPLETE_REPLAY", {"unfinished_tiles": unfinished})

        replay_hash = self._hash_payload(move_log)
        return {
            "session_id": session_id,
            "verified": True,
            "failure_code": None,
            "failure_detail": {},
            "replay_hash": replay_hash,
        }

    @staticmethod
    def _find_tile(board: list[TileState], tile_id: str) -> TileState | None:
        for tile in board:
            if tile.tile_id == tile_id and not tile.removed and not tile.in_slot:
                return tile
        return None

    @staticmethod
    def _move_matches_tile(move: MoveLogItem, tile: TileState) -> bool:
        return (
            move.layer == tile.layer
            and move.x == tile.x
            and move.y == tile.y
            and move.type == tile.type
            and move.slot_hash == tile.slot_hash
        )

    @staticmethod
    def _hash_payload(payload: object) -> str:
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return sha256(raw.encode()).hexdigest()

    def _failed(
        self,
        session_id: str,
        failure_code: str,
        details: dict[str, object] | None = None,
    ) -> dict[str, object]:
        return {
            "session_id": session_id,
            "verified": False,
            "failure_code": failure_code,
            "failure_detail": details or {},
            "replay_hash": "",
        }


class ReplayService:
    def __init__(self) -> None:
        self._repository = SessionRepository()
        self._verifier = ReplayVerifier()

    def upload_move_log(self, session_id: str, payload: MoveLogUploadRequest) -> dict[str, object]:
        existing = self._repository.get_idempotent_response(payload.request_id)
        if existing is not None:
            return existing

        move_log = [move.model_dump() for move in payload.moves]
        verify_result = self._verifier.verify(session_id, move_log)
        archive_id = sha256(f"{payload.request_id}:{session_id}".encode()).hexdigest()
        archive = {
            "archive_id": archive_id,
            "session_id": session_id,
            "payload_uri": f"memory://move-log/{archive_id}",
            "payload_checksum": self._verifier._hash_payload(move_log),
            "slot_state_hash": str(payload.moves[-1].slot_hash),
            "created_at": datetime.now(UTC).isoformat(),
        }
        self._repository.save_move_archive(archive)
        result = {
            "result_id": sha256(f"verify:{payload.request_id}".encode()).hexdigest(),
            **verify_result,
            "archive": archive,
        }
        self._repository.save_verify_result(result)
        self._repository.save_idempotent_response(payload.request_id, result)
        self._repository.update_session(
            session_id,
            status="SUCCESS" if result["verified"] else "REVIEW_FAILED",
        )
        return result


class VerifyPipelineService:
    def submit_completion(
        self,
        session_id: str,
        payload: MoveLogUploadRequest,
    ) -> dict[str, object]:
        task_id = sha256(f"verify-task:{payload.request_id}:{session_id}".encode()).hexdigest()
        task = {
            "task_id": task_id,
            "session_id": session_id,
            "request_id": payload.request_id,
            "moves": [move.model_dump() for move in payload.moves],
            "status": "VERIFYING",
        }
        VERIFY_TASKS[task_id] = task
        SessionRepository().update_session(session_id, status="VERIFYING")
        return {"task_id": task_id, "session_id": session_id, "status": "VERIFYING"}

    def get_task(self, task_id: str) -> dict[str, object] | None:
        task = VERIFY_TASKS.get(task_id)
        return dict(task) if task else None

    def finish_task(self, task_id: str, result: dict[str, object]) -> dict[str, object]:
        task = VERIFY_TASKS[task_id]
        task["status"] = "SUCCESS" if result["verified"] else "REVIEW_FAILED"
        task["result"] = result
        return dict(task)
