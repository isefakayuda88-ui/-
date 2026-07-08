from fastapi import APIRouter

from services.api.app.modules.prop_ad.schemas import RewardCallbackRequest
from services.api.app.modules.prop_ad.service import RewardGrantService

router = APIRouter(tags=["prop_ad"])


@router.post("/api/v1/ad/wechat/reward-callback")
def reward_callback(payload: RewardCallbackRequest) -> dict[str, object]:
    return {
        "data": RewardGrantService().handle_callback(
            request_id=payload.request_id,
            user_id=payload.user_id,
            session_id=payload.session_id,
            ad_unit=payload.ad_unit,
            completed=payload.completed,
        )
    }
