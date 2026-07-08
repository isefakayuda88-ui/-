from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from services.api.app.modules.level.schemas import (
    LevelDraftPayload,
    LevelPublishRequest,
    LevelRollbackRequest,
    LevelRolloutRequest,
)
from services.api.app.modules.level.service import (
    LevelPublishService,
    LevelRolloutService,
    LevelService,
    LevelValidationService,
    SolverTaskService,
    TodayLevelService,
)

router = APIRouter(tags=["level"])


@router.post("/api/v1/admin/levels/drafts")
def create_level_draft(payload: LevelDraftPayload) -> dict[str, object]:
    return {"data": LevelService().create_draft(payload)}


@router.get("/api/v1/admin/levels/drafts/{draft_id}")
def read_level_draft(draft_id: str) -> dict[str, object]:
    return {"data": LevelService().get_draft(draft_id)}


@router.put("/api/v1/admin/levels/drafts/{draft_id}")
def update_level_draft(draft_id: str, payload: LevelDraftPayload) -> dict[str, object]:
    return {"data": LevelService().update_draft(draft_id, payload)}


@router.post("/api/v1/admin/levels/drafts/{draft_id}/validate")
def validate_level_draft(draft_id: str) -> dict[str, object]:
    draft = LevelService().get_draft(draft_id)
    return {"data": LevelValidationService().validate_draft(draft)}


@router.post("/api/v1/admin/levels/{draft_id}/solver-tasks")
def create_solver_task(draft_id: str) -> dict[str, object]:
    return {"data": SolverTaskService().create_task(draft_id)}


@router.get("/api/v1/admin/solver-tasks/{task_id}/events")
def read_solver_events(task_id: str) -> StreamingResponse:
    events = SolverTaskService().get_task_events(task_id)
    return StreamingResponse(iter([events]), media_type="text/event-stream")


@router.post("/api/v1/admin/levels/{draft_id}/publish")
def publish_level(draft_id: str, payload: LevelPublishRequest) -> dict[str, object]:
    return {"data": LevelPublishService().publish(draft_id, payload)}


@router.post("/api/v1/admin/levels/{level_id}/rollout")
def rollout_level(level_id: str, payload: LevelRolloutRequest) -> dict[str, object]:
    return {"data": LevelRolloutService().rollout(level_id, payload)}


@router.post("/api/v1/admin/levels/{level_id}/rollback")
def rollback_level(level_id: str, payload: LevelRollbackRequest) -> dict[str, object]:
    return {"data": LevelRolloutService().rollback(level_id, payload)}


@router.get("/api/v1/game/today-level")
def read_today_level(date: str | None = None) -> dict[str, object]:
    return {"data": TodayLevelService().get_today_level(date)}
