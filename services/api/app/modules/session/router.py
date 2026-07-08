from fastapi import APIRouter

from services.api.app.modules.session.schemas import SessionCreateRequest
from services.api.app.modules.session.service import SessionService

router = APIRouter(prefix="/api/v1/game/sessions", tags=["session"])


@router.post("")
def create_session(payload: SessionCreateRequest) -> dict[str, object]:
    return {"data": SessionService().create_session(payload)}
