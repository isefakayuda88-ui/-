from services.api.app.core.errors import BusinessError
from services.api.app.modules.replay.service import ReplayVerifier, VerifyPipelineService
from services.api.app.modules.session.repository import SessionRepository


def process_verify_task(task_id: str) -> dict[str, object]:
    pipeline = VerifyPipelineService()
    task = pipeline.get_task(task_id)
    if task is None:
        raise BusinessError(
            code="VERIFY_TASK_NOT_FOUND",
            message=f"Verify task not found: {task_id}",
            status_code=404,
        )

    result = ReplayVerifier().verify(str(task["session_id"]), list(task["moves"]))
    status = "SUCCESS" if result["verified"] else "REVIEW_FAILED"
    SessionRepository().update_session(str(task["session_id"]), status=status)
    finished = pipeline.finish_task(task_id, {**result, "status": status})
    return dict(finished["result"])
