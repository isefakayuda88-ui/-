from datetime import datetime

from sqlmodel import Field, SQLModel

from services.api.app.db.types import new_id, utc_now


class LeaderboardScore(SQLModel, table=True):
    __tablename__ = "leaderboard_score"

    score_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(index=True)
    session_id: str = Field(index=True)
    level_id: str = Field(index=True)
    level_version: str = Field(index=True)
    score: int
    elapsed_ms: int
    verified: bool = Field(default=False, index=True)
    ghosted: bool = Field(default=False, index=True)
    province: str | None = Field(default=None, index=True)
    board_type: str = Field(index=True)
    rank_date: str = Field(index=True)
    created_at: datetime = Field(default_factory=utc_now)
