from hashlib import sha256

from services.api.app.core.config import get_settings
from services.api.app.core.errors import BusinessError
from services.api.app.core.ports import WechatAuthResult
from services.api.app.db.types import JsonDict, utc_now
from services.api.app.modules.auth.schemas import UserProfileResponse, WechatLoginResponse

PROVINCE_ATTRIBUTIONS: dict[str, JsonDict] = {}


class MockWechatAuthAdapter:
    def exchange_code(self, code: str) -> WechatAuthResult:
        digest = sha256(code.encode("utf-8")).hexdigest()[:16]
        return WechatAuthResult(
            openid=f"mock_openid_{digest}",
            unionid=f"mock_union_{digest}",
            session_key=f"mock_session_{digest}",
        )


class AuthService:
    def __init__(self) -> None:
        self._settings = get_settings()
        self._wechat_auth = MockWechatAuthAdapter()

    def wechat_login(self, code: str) -> WechatLoginResponse:
        if not self._settings.wechat_mock_login:
            raise BusinessError(
                code="WECHAT_ADAPTER_NOT_CONFIGURED",
                message="Wechat login adapter is not configured for this environment.",
                status_code=503,
            )

        auth_result = self._wechat_auth.exchange_code(code)
        user_id = auth_result.openid.replace("mock_openid_", "user_")
        token_seed = sha256(f"{auth_result.openid}:{auth_result.session_key}".encode())
        token = token_seed.hexdigest()
        return WechatLoginResponse(
            access_token=f"mock_access_{token[:24]}",
            refresh_token=f"mock_refresh_{token[24:48]}",
            user_profile=UserProfileResponse(
                user_id=user_id,
                nickname="Local Player",
                avatar_url=None,
                province=None,
                province_source="mock",
            ),
        )


class ProvinceAttributionService:
    def upsert(
        self,
        user_id: str,
        province: str,
        province_source: str,
        source_confidence: float,
    ) -> JsonDict:
        attribution = {
            "user_id": user_id,
            "province": province,
            "province_source": province_source,
            "source_confidence": source_confidence,
            "updated_at": utc_now().isoformat(),
        }
        PROVINCE_ATTRIBUTIONS[user_id] = attribution
        return dict(attribution)

    def get(self, user_id: str) -> JsonDict | None:
        attribution = PROVINCE_ATTRIBUTIONS.get(user_id)
        return dict(attribution) if attribution else None
