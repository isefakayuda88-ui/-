from fastapi import APIRouter

from services.api.app.modules.auth.schemas import WechatLoginRequest
from services.api.app.modules.auth.service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/wechat-login")
def wechat_login(payload: WechatLoginRequest) -> dict[str, object]:
    return {"data": AuthService().wechat_login(payload.code).model_dump()}
