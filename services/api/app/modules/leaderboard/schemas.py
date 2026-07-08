from pydantic import BaseModel


class LeaderboardModuleStatus(BaseModel):
    module: str = "leaderboard"
