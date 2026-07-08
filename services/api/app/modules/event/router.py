from fastapi import APIRouter

from services.api.app.modules.event.schemas import EventBatchRequest
from services.api.app.modules.event.service import EventService

router = APIRouter(prefix="/api/v1/events", tags=["event"])


@router.post("/batch")
def collect_events(payload: EventBatchRequest) -> dict[str, object]:
    return {"data": EventService().batch_collect(payload)}
