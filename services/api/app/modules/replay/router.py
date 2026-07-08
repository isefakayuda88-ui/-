from fastapi import APIRouter

from services.api.app.modules.replay.schemas import MoveLogUploadRequest
from services.api.app.modules.replay.service import ReplayService, VerifyPipelineService

router = APIRouter(tags=["replay"])


@router.post("/api/v1/game/sessions/{session_id}/move-log")
def upload_move_log(session_id: str, payload: MoveLogUploadRequest) -> dict[str, object]:
    return {"data": ReplayService().upload_move_log(session_id, payload)}


@router.post("/api/v1/game/sessions/{session_id}/completion")
def submit_completion(session_id: str, payload: MoveLogUploadRequest) -> dict[str, object]:
    return {"data": VerifyPipelineService().submit_completion(session_id, payload)}
