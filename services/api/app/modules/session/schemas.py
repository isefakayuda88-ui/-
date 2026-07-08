from pydantic import BaseModel


class SessionModuleStatus(BaseModel):
    module: str = "session"


class SessionCreateRequest(BaseModel):
    user_id: str
