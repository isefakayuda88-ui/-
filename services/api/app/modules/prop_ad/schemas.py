from pydantic import BaseModel


class PropAdModuleStatus(BaseModel):
    module: str = "prop_ad"


class RewardCallbackRequest(BaseModel):
    request_id: str
    user_id: str
    session_id: str
    ad_unit: str
    completed: bool
