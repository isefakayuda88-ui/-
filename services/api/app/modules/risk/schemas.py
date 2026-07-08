from pydantic import BaseModel


class RiskModuleStatus(BaseModel):
    module: str = "risk"
