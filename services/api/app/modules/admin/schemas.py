from pydantic import BaseModel


class AdminModuleStatus(BaseModel):
    module: str = "admin"
