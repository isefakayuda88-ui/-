from pydantic import BaseModel


class AuthModuleStatus(BaseModel):
    module: str = "auth"


class WechatLoginRequest(BaseModel):
    code: str


class UserProfileResponse(BaseModel):
    user_id: str
    nickname: str
    avatar_url: str | None = None
    province: str | None = None
    province_source: str


class WechatLoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    user_profile: UserProfileResponse
