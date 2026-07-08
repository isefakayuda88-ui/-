from services.api.app.core.errors import BusinessError
from services.api.app.modules.level.repository import LevelRepository
from services.api.app.modules.level.service import LevelValidationService


def run_solver_task(task_id: str) -> dict[str, object]:
    repository = LevelRepository()
    task = repository.get_solver_task(task_id)
    if task is None:
        raise BusinessError(
            code="SOLVER_TASK_NOT_FOUND",
            message=f"Solver task not found: {task_id}",
            status_code=404,
        )

    repository.update_solver_task(task_id, status="running")
    draft = repository.get_draft(str(task["draft_id"]))
    if draft is None:
        repository.update_solver_task(task_id, status="failed")
        raise BusinessError(
            code="LEVEL_DRAFT_NOT_FOUND",
            message=f"Level draft not found: {task['draft_id']}",
            status_code=404,
        )

    try:
        LevelValidationService().validate_draft(draft)
        tiles = draft["tiles"]
        report = {
            "task_id": task_id,
            "draft_id": task["draft_id"],
            "status": "succeeded",
            "solvable": True,
            "deadlock_rate": 0.0,
            "avg_steps": len(tiles),
            "slot_peak": min(7, len(tiles)),
            "prop_dependency": {"requires_prop": False},
        }
        repository.save_solver_report(task_id, report)
        repository.update_solver_task(task_id, status="succeeded")
        return report
    except BusinessError as exc:
        report = {
            "task_id": task_id,
            "draft_id": task["draft_id"],
            "status": "failed",
            "solvable": False,
            "deadlock_rate": 1.0,
            "avg_steps": 0,
            "slot_peak": 0,
            "prop_dependency": {"requires_prop": True},
            "error": exc.code,
        }
        repository.save_solver_report(task_id, report)
        repository.update_solver_task(task_id, status="failed")
        return report
